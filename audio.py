import numpy as np
import librosa


def load_audio(path):
    samples, sample_rate = librosa.load(
        path,
        sr=None,      # Keep original sample rate
        mono=True     # Convert stereo to mono
    )

    return samples, sample_rate


def to_mono(samples):
    samples = np.asarray(samples, dtype=np.float32)
    if samples.ndim == 1:
        return samples
    if samples.ndim == 2:
        return np.mean(samples, axis=1)
    if samples.ndim > 2:
        samples = np.reshape(samples, (samples.shape[0], -1))
        return np.mean(samples, axis=1)
    return samples


def capture_microphone(sample_rate=44100, seconds=0.1):
    try:
        import sounddevice as sd
    except ImportError as exc:
        raise RuntimeError("sounddevice is required for microphone input") from exc

    samples = sd.rec(int(seconds * sample_rate), samplerate=sample_rate, channels=1, dtype='float32')
    sd.wait()
    mono = to_mono(samples)
    peak = np.max(np.abs(mono)) if len(mono) else 0.0
    if peak > 0:
        mono = mono / max(peak, 0.05)
    return mono, sample_rate
