import unittest

import numpy as np

from audio import to_mono


class AudioHelpersTests(unittest.TestCase):
    def test_to_mono_converts_stereo_audio_to_single_channel(self):
        stereo = np.array([[0.2, 0.4], [0.6, 0.8]], dtype=np.float32)

        mono = to_mono(stereo)

        np.testing.assert_allclose(mono, np.array([0.3, 0.7], dtype=np.float32))


if __name__ == "__main__":
    unittest.main()
