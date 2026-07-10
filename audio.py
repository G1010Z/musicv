import librosa

def load_audio(path):
    samples, sample_rate = librosa.load(
        path,
        sr=None,      # Keep original sample rate
        mono=True     # Convert stereo to mono
    )

    return samples, sample_rate
