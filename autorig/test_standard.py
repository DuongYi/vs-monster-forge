import unittest
from standard import *


class Standard(unittest.TestCase):
    def test_controller(self):
        for n in (27, 28, 32):
            p = read(ROOT / f"profiles/{n}-v04.json")
            src = (
                ROOT.parent.parent
                / "fights-break-sphere-client/Assets/Boss/BossStory"
                / p["source"]
            )
            a = scan(src if src.exists() else ROOT / "fixtures" / str(n))
            self.assertEqual(len(a), 9)
            self.assertTrue(a["Attack_1"]["clip"].endswith("_Skill.anim"))
            self.assertEqual(a["S1_Tung"]["duration"], 0.45)
            proportions(p)
            del a["S2_Tung"]
            with self.assertRaises(ValueError):
                validate(a)

    def test_bad_size(self):
        p = read(ROOT / "profiles/27-v04.json")
        p["repairs"]["arm3"]["rect"] = [0, 100, 460, 360]
        with self.assertRaises(ValueError):
            proportions(p)
