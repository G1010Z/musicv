import numpy as np
import pygame


def normalize_samples(samples):
    samples = np.asarray(samples, dtype=np.float32)
    if samples.ndim != 1:
        samples = samples.flatten()
    if len(samples) == 0:
        return np.zeros(1, dtype=np.float32)

    max_abs = np.max(np.abs(samples))
    if max_abs <= 0:
        return np.zeros(len(samples), dtype=np.float32)

    normalized = samples / max_abs
    return np.clip(normalized, -1.0, 1.0)


def _prepare_samples(samples, width):
    samples = np.asarray(samples, dtype=np.float32)
    if samples.ndim != 1:
        samples = samples.flatten()
    if len(samples) == 0:
        return np.zeros(width, dtype=np.float32)

    samples = normalize_samples(samples)

    if len(samples) > width:
        step = len(samples) // width
        samples = samples[::step][:width]
    else:
        samples = np.pad(samples, (0, max(0, width - len(samples))), mode='constant')

    return samples


def draw_waveform(screen, samples, width, height, color=(0, 255, 0), previous=None, smoothing=0.22):
    samples = _prepare_samples(samples, width)
    if previous is not None and len(previous) == len(samples):
        samples = previous * (1.0 - smoothing) + samples * smoothing

    middle = height // 2
    points = [
        (x, middle - int(sample * middle * 0.9))
        for x, sample in enumerate(samples)
    ]

    pygame.draw.line(screen, (50, 50, 50), (0, middle), (width, middle), 1)
    if len(points) > 1:
        pygame.draw.lines(screen, color, False, points, 2)

    return samples


def draw_spectrum(screen, samples, sample_rate, width, height, color=(0, 170, 255), prev_magnitude=None, smoothing=0.25, bar_count=80):
    samples = np.asarray(samples, dtype=np.float32)
    if len(samples) == 0:
        return None

    samples = normalize_samples(samples)
    window = np.hanning(len(samples))
    magnitude = np.abs(np.fft.rfft(samples * window))
    magnitude = magnitude[:bar_count]
    max_value = np.max(magnitude)
    if max_value <= 0:
        return None

    magnitude = magnitude / max_value
    if prev_magnitude is not None and len(prev_magnitude) == len(magnitude):
        magnitude = prev_magnitude * (1.0 - smoothing) + magnitude * smoothing

    bar_width = width / bar_count
    max_bar_height = height * 0.35

    for index, value in enumerate(magnitude):
        bar_height = int(value * max_bar_height)
        x = int(index * bar_width)
        y = height - bar_height - 20
        rect = pygame.Rect(x, y, int(bar_width * 0.9), bar_height)
        bar_color = (0, 170 + int(value * 85), 255)
        pygame.draw.rect(screen, bar_color, rect)

    pygame.draw.line(screen, (100, 100, 100), (0, height - 20), (width, height - 20), 2)
    return magnitude


def draw_live_meter(screen, samples, width, height, color=(255, 80, 80)):
    samples = np.asarray(samples, dtype=np.float32)
    if len(samples) == 0:
        return

    rms = float(np.sqrt(np.mean(np.square(samples))))
    meter_width = int(width * 0.4)
    meter_height = 18
    x = width // 2 - meter_width // 2
    y = height - 70

    level = min(1.0, rms * 10.0)
    fill_width = int(meter_width * level)
    pygame.draw.rect(screen, (40, 40, 40), pygame.Rect(x, y, meter_width, meter_height), border_radius=6)
    pygame.draw.rect(screen, color, pygame.Rect(x, y, fill_width, meter_height), border_radius=6)

    font = pygame.font.SysFont(None, 22)
    label = font.render(f"Mic: {level:.2f}", True, (240, 240, 240))
    screen.blit(label, (x, y - 24))


def draw_controls(screen, width, height, is_playing, is_paused):
    font = pygame.font.SysFont(None, 20)
    play_label = "Play" if not is_playing or is_paused else "Pause"
    stop_label = "Stop"
    status_text = "Paused" if is_paused else ("Playing" if is_playing else "Stopped")

    button_width = 120
    button_height = 30
    padding = 12
    play_rect = pygame.Rect(padding, height - button_height - padding, button_width, button_height)
    stop_rect = pygame.Rect(padding * 2 + button_width, height - button_height - padding, button_width, button_height)

    pygame.draw.rect(screen, (50, 50, 80), play_rect, border_radius=8)
    pygame.draw.rect(screen, (50, 50, 80), stop_rect, border_radius=8)
    pygame.draw.rect(screen, (120, 120, 180), play_rect, 2, border_radius=8)
    pygame.draw.rect(screen, (120, 120, 180), stop_rect, 2, border_radius=8)

    play_text = font.render(play_label, True, (230, 230, 230))
    stop_text = font.render(stop_label, True, (230, 230, 230))
    screen.blit(play_text, (play_rect.x + 16, play_rect.y + 6))
    screen.blit(stop_text, (stop_rect.x + 20, stop_rect.y + 6))

    hint = font.render("Space=Play/Pause  S=Stop  R=Restart", True, (220, 220, 220))
    screen.blit(hint, (padding, padding))
    state = font.render(f"Status: {status_text}", True, (220, 220, 220))
    screen.blit(state, (padding, padding + 22))

    return play_rect, stop_rect
