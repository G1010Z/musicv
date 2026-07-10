import sys
from pathlib import Path

import pygame

from audio import load_audio
from renderer import draw_controls, draw_spectrum, draw_waveform


script_dir = Path(__file__).resolve().parent
AUDIO_FILE = Path(sys.argv[1]) if len(sys.argv) > 1 else script_dir / "Money.mp3"

if not AUDIO_FILE.exists():
    print(f"Audio file not found: {AUDIO_FILE}")
    sys.exit(1)

pygame.init()

WIDTH = 800
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Music Visualizer")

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

while running:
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
    draw_controls(screen, WIDTH, HEIGHT, is_playing, paused)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
