import unittest

import numpy as np

from audio import to_mono
from renderer import normalize_samples


class AudioHelpersTests(unittest.TestCase):
    def test_to_mono_converts_stereo_audio_to_single_channel(self):
        stereo = np.array([[0.2, 0.4], [0.6, 0.8]], dtype=np.float32)

        mono = to_mono(stereo)

        np.testing.assert_allclose(mono, np.array([0.3, 0.7], dtype=np.float32))

    def test_normalize_samples_scales_small_microphone_values(self):
        samples = np.array([0.002, -0.004], dtype=np.float32)

        normalized = normalize_samples(samples)

        np.testing.assert_allclose(normalized, np.array([0.5, -1.0], dtype=np.float32))


if __name__ == "__main__":
    unittest.main()
