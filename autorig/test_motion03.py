import unittest
from pathlib import Path
import numpy as np
from engine import read, build, ROOT
from tempfile import TemporaryDirectory
from PIL import Image
import cv2


class Motion03(unittest.TestCase):
    def test_build(self):
        for n in (27, 28, 32):
            with self.subTest(n=n), TemporaryDirectory() as tmp:
                p = read(ROOT / "profiles" / f"{n}-v03.json")
                out = Path(tmp)
                build(p, ROOT / "samples" / str(n), out)
                d = read(out / "rig.json")
                names = {b["name"] for b in d["bones"]}
                self.assertTrue({"shoulder1", "shoulder2", "thigh1", "thigh2"} <= names)
                self.assertIn("alpha", d["animations"]["Death"]["slots"]["fall1"])
                if n == 28:
                    a = np.asarray(Image.open(out / "body.png"))[:, :, 3]
                    self.assertFalse(np.any(a[400:462,262:275]))
                    self.assertEqual(
                        cv2.connectedComponents((a > 5).astype("uint8"))[0], 2
                    )
                if n == 32:
                    for k in ("leg1", "leg2"):
                        self.assertEqual(p["repairs"][k]["file"], "boots.png")
                        self.assertLessEqual(p["repairs"][k]["rect"][3], 95)
