import unittest
from detect import detect
from pathlib import Path
import numpy as np
from PIL import Image


class TestBoss(unittest.TestCase):
    def test_examples(self):
        for n, count in [(27, 2), (28, 4), (32, 2)]:
            with self.subTest(n=n):
                src = Path(__file__).parent / "samples" / str(n)
                profile = detect(src, str(n))
                self.assertEqual(len(profile["legs"]), count)
                self.assertEqual(len(profile["cuts"]), 4)
                alpha = np.array(Image.open(src / "1.png").convert("RGBA"))[:, :, 3]
                for leg in profile["legs"]:
                    x, y = leg[-1]
                    self.assertGreater(alpha[y, x], 80)
                self.assertEqual(len(profile["arms"]), 4 - count)
