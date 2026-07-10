import argparse
import sys
from pathlib import Path

import numpy as np
import pygame

from audio import capture_microphone, load_audio
from renderer import draw_controls, draw_live_meter, draw_spectrum, draw_waveform


script_dir = Path(__file__).resolve().parent


def parse_args():
    parser = argparse.ArgumentParser(description="Visualize audio from a file or your microphone")
    parser.add_argument("audio_file", nargs="?", default=None, help="Path to an audio file")
    parser.add_argument("--mic", action="store_true", help="Use live microphone input instead of an audio file")
    return parser.parse_args()


args = parse_args()
use_microphone = args.mic
AUDIO_FILE = Path(args.audio_file) if args.audio_file else script_dir / "12.mp3"

pygame.init()

WIDTH = 800
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Music Visualizer")

if use_microphone:
    try:
        samples, sample_rate = capture_microphone(sample_rate=44100, seconds=0.1)
        print("Microphone input active")
    except RuntimeError as exc:
        print(str(exc))
        sys.exit(1)
else:
    if not AUDIO_FILE.exists():
        print(f"Audio file not found: {AUDIO_FILE}")
        sys.exit(1)

    samples, sample_rate = load_audio(str(AUDIO_FILE))
    print("Sample rate:", sample_rate)
    print("Samples:", len(samples))
    print("Duration:", len(samples) / sample_rate)

    try:
        pygame.mixer.quit()
        pygame.mixer.init(frequency=sample_rate)
        pygame.mixer.music.load(str(AUDIO_FILE))
        pygame.mixer.music.play()
        print(f"Playing {AUDIO_FILE.name}")
    except pygame.error as exc:
        print("Warning: unable to play audio with pygame.mixer:", exc)

BUFFER_SIZE = 4096
clock = pygame.time.Clock()

running = True
paused = False
paused_position_ms = 0
prev_wave = None
prev_spectrum = None
smoothed_buffer = None

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    if use_microphone:
        try:
            samples, sample_rate = capture_microphone(sample_rate=44100, seconds=0.05)
        except RuntimeError:
            samples = np.zeros(BUFFER_SIZE, dtype=np.float32)
            sample_rate = 44100

        buffer = samples[:BUFFER_SIZE]
        if len(buffer) < BUFFER_SIZE:
            buffer = list(buffer) + [0.0] * (BUFFER_SIZE - len(buffer))
        buffer = np.asarray(buffer, dtype=np.float32)
        if smoothed_buffer is None:
            smoothed_buffer = buffer.copy()
        else:
            smoothed_buffer = smoothed_buffer * 0.7 + buffer * 0.3
        buffer = smoothed_buffer
        is_playing = True
        paused = False
        elapsed_ms = 0
    else:
        music_busy = pygame.mixer.music.get_busy()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if paused:
                        if music_busy:
                            pygame.mixer.music.unpause()
                        else:
                            pygame.mixer.music.play()
                        paused = False
                    else:
                        pygame.mixer.music.pause()
                        paused = True
                        paused_position_ms = max(0, pygame.mixer.music.get_pos())
                elif event.key == pygame.K_s:
                    pygame.mixer.music.stop()
                    paused = True
                    paused_position_ms = 0
                elif event.key == pygame.K_r:
                    pygame.mixer.music.play()
                    paused = False
                    paused_position_ms = 0
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                play_rect, stop_rect = draw_controls(screen, WIDTH, HEIGHT, music_busy, paused)
                if play_rect.collidepoint(event.pos):
                    if paused:
                        if music_busy:
                            pygame.mixer.music.unpause()
                        else:
                            pygame.mixer.music.play()
                        paused = False
                    else:
                        pygame.mixer.music.pause()
                        paused = True
                        paused_position_ms = max(0, pygame.mixer.music.get_pos())
                elif stop_rect.collidepoint(event.pos):
                    pygame.mixer.music.stop()
                    paused = True
                    paused_position_ms = 0

        if paused:
            elapsed_ms = paused_position_ms
            is_playing = False
        else:
            elapsed_ms = pygame.mixer.music.get_pos()
            if elapsed_ms < 0:
                elapsed_ms = 0
            is_playing = music_busy

        offset = int(elapsed_ms / 1000.0 * sample_rate)
        offset = max(0, min(offset, len(samples) - BUFFER_SIZE))

        buffer = samples[offset:offset + BUFFER_SIZE]
        if len(buffer) < BUFFER_SIZE:
            buffer = list(buffer) + [0.0] * (BUFFER_SIZE - len(buffer))

    screen.fill((12, 12, 12))
    prev_wave = draw_waveform(screen, buffer, WIDTH, HEIGHT, previous=prev_wave)
    prev_spectrum = draw_spectrum(screen, buffer, sample_rate, WIDTH, HEIGHT, prev_magnitude=prev_spectrum)
    if use_microphone:
        draw_live_meter(screen, buffer, WIDTH, HEIGHT)
    draw_controls(screen, WIDTH, HEIGHT, is_playing, paused)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
