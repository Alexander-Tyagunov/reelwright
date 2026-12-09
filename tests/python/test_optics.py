"""Proofs for reel_blender.optics (thin-lens arithmetic, no Blender). Run: python3 -m unittest discover -s tests/python"""
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "plugin", "skills", "video", "blender", "reel_blender"))
import optics as O  # noqa: E402


class Optics(unittest.TestCase):
    def test_focused_point_is_sharp(self):
        self.assertEqual(O.blur_m(0.04, 11, 0.2, 0.2), 0.0)

    def test_blur_grows_with_square_of_closeness(self):
        # the same 2 cm behind focus at 0.2 m vs 0.6 m: about 9x the blur closer in (blur ~ offset / distance^2)
        near = O.blur_m(0.04, 11, 0.2, 0.22)
        far = O.blur_m(0.04, 11, 0.6, 0.62)
        self.assertGreater(near / far, 8.0)

    def test_fstop_solves_the_blur_limit(self):
        f, s, d, sensor, px = 0.035, 0.18, 0.24, 36.0, 1920
        n = O.fstop_for(f, s, d, 1.5, sensor, px)
        self.assertAlmostEqual(O.blur_px(f, n, s, d, sensor, px), 1.5, places=6)

    def test_span_balances_near_and_far(self):
        f, sensor, px = 0.04, 36.0, 1920
        s, n = O.fstop_for_span(f, 0.15, 0.30, 2.0, sensor, px)
        a, b = O.blur_px(f, n, s, 0.15, sensor, px), O.blur_px(f, n, s, 0.30, sensor, px)
        self.assertAlmostEqual(a, b, places=6)
        self.assertLessEqual(max(a, b), 2.0 + 1e-9)

    def test_jobs_film_regression(self):
        # the published jobs film: 40 mm, f/9, focus on Pip at 0.17 m; a card 4 cm behind her blurs ~14 px, a third
        # of its 40 px letters: unreadable. The f-number that holds it under 2 px is above f/60
        self.assertGreater(O.blur_px(0.04, 9, 0.17, 0.21, 36.0, 1920), 12.0)
        self.assertGreater(O.fstop_for(0.04, 0.17, 0.21, 2.0, 36.0, 1920), 60.0)


if __name__ == "__main__":
    unittest.main()
