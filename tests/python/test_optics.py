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



class FocusSubjects(unittest.TestCase):
    """Which depths the focus fit holds (shot_lint.fit_focus calls optics.focus_depths per pose)."""

    def test_off_screen_subject_does_not_set_focus(self):
        # jobs film W02d: Pip 2 cm behind the lens was the focus subject, so the set 0.3-0.5 m away rendered soft
        ds = O.focus_depths([(-0.02, 0.5, 0.5)], looked_at=[0.3, 0.5])
        self.assertEqual(ds, [0.3, 0.5])
        s = O.focus_between(min(ds), max(ds))
        self.assertTrue(0.3 <= s <= 0.5)

    def test_subject_beside_the_frame_does_not_count(self):
        self.assertEqual(O.focus_depths([(0.2, 1.3, 0.5), (0.2, 0.5, -0.1)], looked_at=[0.4]), [0.4])

    def test_subject_in_frame_counts_and_skips_the_ray_grid(self):
        called = []
        ds = O.focus_depths([(0.18, 0.0, 1.0), (0.05, 2.0, 0.5)], [0.24], lambda: called.append(1) or [9.0])
        self.assertEqual(ds, [0.18, 0.24])
        self.assertEqual(called, [])

    def test_prominent_card_holds_focus_without_a_subject(self):
        self.assertEqual(O.focus_depths([(0.1, 1.5, 0.5)], [0.22], [0.9]), [0.22])

    def test_nothing_in_frame_and_no_grid_falls_back_to_half_a_metre(self):
        self.assertEqual(O.focus_depths([], looked_at=lambda: []), [0.5])

    def test_nothing_sharp_threshold(self):
        # an all-soft frame (W02d ~0 %) fails; a good wide with a small figure (W01a/W01b ~2 %) passes; 4 % misfired
        self.assertTrue(O.nothing_sharp(0.0))
        self.assertTrue(O.nothing_sharp(0.014))
        self.assertFalse(O.nothing_sharp(0.02))


if __name__ == "__main__":
    unittest.main()
