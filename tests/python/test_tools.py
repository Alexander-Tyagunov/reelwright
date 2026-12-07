"""Proofs for the Python tools shipped in the plugin. Run: python3 -m unittest discover -s tests/python -v
Needs numpy, matplotlib, Pillow and ffmpeg. Each test builds its own synthetic input in a temp dir."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SK = os.path.join(ROOT, "plugin", "skills")
for sub in ("ink-doodle", "ink-doodle/library", "video/audio", "video/doodle", "video/captions"):
    sys.path.insert(0, os.path.join(SK, sub))
os.environ.setdefault("REEL_DOODLE_FONTS", os.path.join(SK, "video", "doodle", "fonts"))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.path import Path  # noqa: E402


def ffprobe_duration(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True, check=True).stdout)


class InkEngine(unittest.TestCase):
    def setUp(self):
        import ink
        self.ink = ink

    def test_hatching_stays_inside_its_shape(self):
        d = self.ink.Drawing(1)
        poly = np.array([(0, 0), (40, 0), (40, 30), (0, 30), (0, 0)], float)
        d.hatch(poly, gap=3)
        hs = [s for s in d.strokes if s.kind == "hatch"]
        self.assertGreater(len(hs), 5)
        inside = Path(poly).contains_points(np.vstack([np.column_stack([s.x, s.y]) for s in hs]), radius=0.5)
        self.assertGreater(inside.mean(), 0.99)

    def test_side_hatching_keeps_to_the_side(self):
        d = self.ink.Drawing(2)
        d.hatch(np.array([(0, 0), (100, 0), (100, 50), (0, 50)], float), side="right")
        xs = np.concatenate([s.x for s in d.strokes])
        self.assertGreater(xs.min(), 55)

    def test_outline_is_drawn_twice_and_is_deterministic(self):
        a, b = self.ink.Drawing(5), self.ink.Drawing(5)
        a.rrect(0, 0, 20, 30, 4)
        b.rrect(0, 0, 20, 30, 4)
        self.assertEqual([s.kind for s in a.strokes], ["outline", "outline2"])
        np.testing.assert_allclose(a.strokes[0].x, b.strokes[0].x)

    def test_place_maps_units_to_pixels(self):
        d = self.ink.Drawing(3)
        d.path([0, 10], [0, 0], wob=0)
        s = d.place(100, 200, 4.0)[0]
        self.assertAlmostEqual(s.x[0], 100, delta=1e-6)
        self.assertAlmostEqual(s.x[-1], 140, delta=1e-6)
        self.assertAlmostEqual(s.y[0], 200, delta=1e-6)

    def test_reveal_grows_with_time_and_pencil_follows(self):
        import ink_objects as O
        strokes = O.phone().place(500, 300, 3.0)
        counts, heads = [], []
        for t in (0.1, 0.5, 0.9, 1.5):
            fig = plt.figure(figsize=(4, 3))
            ax = fig.add_axes((0, 0, 1, 1))
            heads.append(self.ink.animate(ax, strokes, 0.0, 1.0, t))
            counts.append(sum(len(line.get_xdata()) for line in ax.lines))
            plt.close(fig)
        self.assertEqual(counts, sorted(counts))
        self.assertIsNotNone(heads[1])
        self.assertIsNone(heads[3])          # finished: no pencil

    def test_dots_fill_and_pencil_leaves_when_done(self):
        d = self.ink.Drawing(4)
        d.dot(0, 0, 3)
        self.assertEqual([s.kind for s in d.strokes], ["fill", "fill"])
        fig = plt.figure(figsize=(2, 2))
        ax = fig.add_axes((0, 0, 1, 1))
        self.assertIsNone(self.ink.animate(ax, d.place(50, 50, 4), 0.0, 1.0, 5.0))
        self.assertEqual(len(ax.patches), 2)
        plt.close(fig)

    def test_page_draws_ink_text_and_arrows_in_time(self):
        import ink_objects as O
        from ink_scene import Page, still
        p = Page().ink(O.lantern(), 300, 100, 3, 0.0, 1.0).text(300, 600, "the guard", 0.5).arrow(100, 100, 500, 100, 1.0)
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "p.png")
            still(p, 0.05, out)
            from PIL import Image
            early = np.asarray(Image.open(out).convert("L"), float)
            still(p, 3.0, out)
            late = np.asarray(Image.open(out).convert("L"), float)
            self.assertGreater((late < 90).mean(), (early < 90).mean())

    def test_every_library_object_builds(self):
        import ink_objects as O
        for f in (O.phone, O.robot, O.person, O.note, O.door, O.lantern, O.bubble, O.stamp_mark,
                  O.customer_with_phone):
            d = f()
            self.assertGreaterEqual(len(d.strokes), 2, f.__name__)        # at least two strokes (a stamp is two frames)
            self.assertTrue(all(np.isfinite(s.x).all() for s in d.strokes), f.__name__)


class IconLibrary(unittest.TestCase):
    """The recognizable-icon vocabulary (icons.py) and its lab (icon_lab.py)."""

    def test_every_icon_builds_with_metadata(self):
        from icons import ICONS
        self.assertGreaterEqual(len(ICONS), 20)
        for name, meta in ICONS.items():
            d = meta["fn"]()
            self.assertGreaterEqual(len(meta["parts"]), 2, name)            # at least two diagnostic parts
            self.assertTrue(meta["view"], name)                             # a canonical view is named
            self.assertGreaterEqual(meta["min_px"], 28, name)
            self.assertTrue(all(np.isfinite(s.x).all() and np.isfinite(s.y).all() for s in d.strokes), name)

    def test_icons_are_deterministic(self):
        from icons import ICONS
        from icon_lab import drawing_hash
        for name, meta in ICONS.items():
            self.assertEqual(drawing_hash(meta["fn"]()), drawing_hash(meta["fn"]()), name)

    def test_line_ink_in_readable_band_at_min_size(self):
        from icons import ICONS
        from icon_lab import ink_coverage
        for name, meta in ICONS.items():
            c = ink_coverage(meta["fn"](), meta["min_px"])
            self.assertGreater(c, 0.08, f"{name} is a ghost at {meta['min_px']} px ({c:.3f})")
            self.assertLess(c, 0.40, f"{name} clots into a blob at {meta['min_px']} px ({c:.3f})")

    def test_second_pen_pass_and_hatching_come_after_details(self):
        import ink
        d = ink.Drawing(1)
        box = d.rrect(0, 0, 100, 100, 5)
        d.hatch(box, gap=6)
        d.path([10, 90], [50, 50])                                          # the detail that names it
        fig, ax = plt.subplots()
        strokes = d.place(0, 0, 1)
        ink.animate(ax, strokes, 0, 1, 0.55)                                # outline + detail fit, not the rest
        ys = [round(float(np.mean(ln.get_ydata())), 0) for ln in ax.lines]
        plt.close(fig)
        self.assertIn(50.0, ys)                                             # the detail is drawn by 55 %

    def test_occlusion_hides_lines_behind(self):
        import ink
        from PIL import Image
        back = ink.Drawing(2); back.outline(np.array([0., 100.]), np.array([50., 50.]))   # both pen passes
        front = ink.Drawing(3)
        sq = np.array([(30, 20), (70, 20), (70, 80), (30, 80), (30, 20)])
        front.occlude(sq); front.poly(sq[:-1])
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "o.png")
            fig = plt.figure(figsize=(1, 1), dpi=100); ax = fig.add_axes((0, 0, 1, 1))
            ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
            ink.animate(ax, back.place(0, 0, 1) + front.place(0, 0, 1), 0, 1, 2)
            fig.savefig(out); plt.close(fig)
            a = np.asarray(Image.open(out).convert("L"), float)
        self.assertLess(a[45:56, 5:20].min(), 120)                          # line visible outside the square
        self.assertGreater(a[45:56, 42:58].min(), 180)                      # and hidden inside it

    def test_lab_ledger_passes_come_from_a_person(self):
        import icon_lab
        led = icon_lab.load()
        for name, entries in led.items():
            for e in entries:
                if e["verdict"] == "pass":
                    self.assertFalse(e.get("by", "").startswith("claude"), name)

    def test_lab_writes_blind_sheets_and_key(self):
        import icon_lab
        with tempfile.TemporaryDirectory() as tmp:
            items = icon_lab.sheets(tmp, seed=1)
            for f in ("blind_film.png", "blind_min.png", "blind_early.png", "key.json"):
                self.assertTrue(os.path.exists(os.path.join(tmp, f)), f)
            key = json.load(open(os.path.join(tmp, "key.json")))
            self.assertEqual(sorted(key.values()), sorted(n for _, n in items))


class DoodleLibrary(unittest.TestCase):
    """The pre-drawn library: cast (Open Peeps), hero icons, 5,525 Tabler icons in ink, one searchable catalogue."""

    def test_catalogue_has_thousands_of_entries_with_metadata_and_licence(self):
        rows = [json.loads(x) for x in open(os.path.join(SK, "ink-doodle", "library", "catalog.jsonl"))]
        self.assertGreater(len(rows), 5000)
        for r in rows:
            for k in ("id", "kind", "name", "tags", "license"):
                self.assertIn(k, r)
        self.assertEqual(len({r["id"] for r in rows}), len(rows))                 # ids unique
        import catalog
        self.assertEqual(sum(1 for _ in catalog.entries()), len(rows))           # index is current

    def test_search_finds_the_right_thing_first(self):
        import catalog
        for q, want in (("angry customer", "cast:customer_angry"), ("con man", "cast:con_man"),
                        ("book", "icon:book"), ("server", "icon:server_rack"), ("receipt", "tabler:receipt"),
                        ("coffee", "cast:customer_coffee"), ("door", "tabler:door")):
            self.assertEqual(catalog.search(q)[0][0], want, q)

    def test_every_tabler_icon_redraws_in_ink(self):
        import tabler_ink
        names = sorted(tabler_ink.lib())
        self.assertGreater(len(names), 5000)
        for n in names[::25]:                                                   # every 25th, about 220 icons
            d = tabler_ink.icon(n)
            self.assertTrue(d.strokes, n)
            self.assertEqual(d.strokes[0].kind, "outline", n)                   # silhouette first, two passes
            xs = np.concatenate([s.x for s in d.strokes]); ys = np.concatenate([s.y for s in d.strokes])
            self.assertTrue(-55 < xs.min() and xs.max() < 55 and -5 < ys.min() and ys.max() < 105, n)

    def test_every_cast_member_composes_and_heads_sit_on_bodies(self):
        import cast
        import peeps
        for n in cast.CAST:
            ch = cast.get(n)
            self.assertGreater(len(ch), 3, n)
            (x0, y0), (x1, y1) = peeps.bbox(ch)
            self.assertLess((y1 - y0) / max(x1 - x0, 1), 2.5, n)                 # one figure, not parts apart
        self.assertNotIn("Killer", {m["body"] for m in cast.CAST.values()})

    def test_laptop_logo_removed(self):
        import peeps
        lid = next(s for s in peeps.data()["parts"]["body"]["Computer"]["shapes"] if s["role"] == "computerColor")
        self.assertEqual(sum(1 for c in lid["c"] if c == 1), 1)                  # one MOVETO: the lid, no holes

    def test_reference_renderer_wipes_in_with_pencil_then_stays(self):
        import cast
        import peeps
        fig, ax = plt.subplots()
        ch = cast.get("customer")
        mid = peeps.draw_character(ax, ch, 0, 0, 300, 0.0, 1.0, 0.5)
        done = peeps.draw_character(ax, ch, 0, 0, 300, 0.0, 1.0, 2.0)
        gone = peeps.draw_character(ax, ch, 0, 0, 300, 0.0, 1.0, 3.0, end=2.5)
        plt.close(fig)
        self.assertIsNotNone(mid)
        self.assertTrue(0 < mid[1] < 300)                                         # pencil at the wipe line
        self.assertIsNone(done)
        self.assertIsNone(gone)

    def test_cast_on_screen_is_reinked_in_the_house_pen(self):
        import cast
        import ink
        for n in cast.CAST:
            d = cast.drawing(n)                                                   # baked, no scipy needed
            pen = [s for s in d.strokes if s.kind in ("outline", "detail")]
            self.assertGreater(len(pen), 20, n)                                   # traced into pen strokes
            self.assertTrue(any(s.kind == "fill" and s.alpha < 0.9 for s in d.strokes), n)   # colour as washes
            self.assertLessEqual(max(s.lw for s in pen), 2.6, n)                  # a fine pen, not the source brush
            fig, ax = plt.subplots()
            self.assertIsNotNone(ink.animate(ax, d.place(0, 0, 3), 0, 1, 0.3))    # draws stroke by stroke
            plt.close(fig)

    def test_page_draws_a_cast_member(self):
        from ink_scene import Page, still
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "c.png")
            still(Page().peep("con_man", 960, 100, 500, 0.0, 1.0, flip=True), 2.0, out)
            a = np.asarray(Image.open(out).convert("L"), float)
        self.assertGreater((a[1080 - 600:1080 - 100, 700:1220] < 90).mean(), 0.05)


class Watercolour(unittest.TestCase):
    """The watercolour pipeline: sheet cutter and stage (numpy, Pillow, ffmpeg only)."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, os.path.join(SK, "watercolour-explainer", "scripts"))
        cls.tmp = tempfile.mkdtemp()
        import cut_sheets
        spec = {"sheets": {"test": {"names": [f"p{i}" for i in range(8)], "character": True, "main_only": ["p4"]}},
                "singles": []}
        sp = os.path.join(cls.tmp, "spec.json")
        json.dump(spec, open(sp, "w"))
        cls.src = os.path.join(SK, "watercolour-explainer", "references", "sample")
        cls.out = os.path.join(cls.tmp, "assets")
        cls.man = cut_sheets.main(sp, cls.src, cls.out)

    def test_cutter_names_trims_and_records_foot_line(self):
        self.assertEqual(len(self.man), 8)
        from PIL import Image
        for k, m in self.man.items():
            im = Image.open(os.path.join(self.out, m["file"]))
            self.assertEqual(im.size, (m["w"], m["h"]))
            self.assertLess(m["w"], 384)                                   # trimmed, not the whole cell
            self.assertEqual(m["foot"], 512 - 481)                         # the figure's feet at y = 480
        self.assertGreater(self.man["test/p3"]["top"], self.man["test/p0"]["top"])   # per-cell offsets kept

    def test_cutter_drops_specks_and_symbols(self):
        from PIL import Image
        for k in ("test/p0", "test/p4"):
            m = self.man[k]
            self.assertLess(m["w"], 120, k)                                # the speck at (20, 20) is gone
        self.assertLess(self.man["test/p4"]["w"], 120)                     # main_only drops the "?"

    def test_stage_reveals_letters_stamps_and_renders(self):
        import wc_stage as W
        W.use(self.out)
        st = W.Stage("paper")
        st.sprite("test/p0", 960, 1000, 600, 0.0, 1.0, poses=[(1.5, "test/p1")])
        st.text("hello", 960, 100, 60, W.RED, 0.2)
        st.stamp("BLOCKED", 960, 400, W.RED, 0.5)
        import numpy as np
        a0 = np.asarray(st.frame(0.0, 2))[..., 0].astype(float)
        a1 = np.asarray(st.frame(0.45, 2))[..., 0].astype(float)
        a2 = np.asarray(st.frame(2.0, 2))[..., 0].astype(float)
        changed = lambda a, b: (abs(a - b) > 30).mean()
        self.assertGreater(changed(a2, a0), changed(a1, a0))               # paints in over time
        self.assertGreater(changed(a2, a0), 0.01)
        out = os.path.join(self.tmp, "s.mp4")
        st.render(1.0, out)
        self.assertAlmostEqual(ffprobe_duration(out), 1.0, delta=0.1)

    def test_prompt_reference_keeps_the_rules_that_worked(self):
        p = open(os.path.join(SK, "watercolour-explainer", "references", "chatgpt_prompt_runs.md")).read()
        for rule in ("NEW", "style reference", "4 columns x 2 rows", "No text", "transparent"):
            self.assertIn(rule.lower(), p.lower(), rule)

class LoopedBed(unittest.TestCase):
    def test_bed_has_the_asked_length(self):
        import build_bed
        sr = build_bed.SR
        t = np.arange(int(40 * sr)) / sr
        x = (0.2 * np.sin(2 * np.pi * 220 * t) * (1 + 0.3 * np.sin(2 * np.pi * 0.5 * t)))[:, None].repeat(2, 1)
        plan = {"start": 5.0, "len": 10.0, "beat": 0.5}
        for total in (8.0, 30.0, 70.0, 125.0):
            out, _ = build_bed.build(x.astype(np.float32), plan, total)
            got = len(out) / sr
            self.assertGreaterEqual(got, total - 0.05, total)
            self.assertLessEqual(got, total + 12.0, total)


class EmptyPageCheck(unittest.TestCase):
    def test_flags_a_voice_over_an_empty_page(self):
        import qa_blank
        with tempfile.TemporaryDirectory() as tmp:
            vid = os.path.join(tmp, "v.mp4")
            # 3 s plain paper, then 3 s with dark scribbles
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0xf2e9d6:s=640x360:d=3",
                            "-f", "lavfi", "-i", "color=c=0xf2e9d6:s=640x360:d=3",
                            "-filter_complex", "[1:v]drawgrid=w=40:h=40:t=3:c=0x2f2a26[g];[0:v][g]concat=n=2:v=1[v]",
                            "-map", "[v]", "-pix_fmt", "yuv420p", vid], check=True)
            tim = os.path.join(tmp, "t.json")
            json.dump([{"id": 1, "start": 0.0, "dur": 3.0}, {"id": 2, "start": 3.1, "dur": 2.8}], open(tim, "w"))
            r = subprocess.run([sys.executable, qa_blank.__file__, vid, tim], capture_output=True, text=True)
            self.assertIn("line  1", r.stdout)
            self.assertNotIn("line  2", r.stdout)


class Captions(unittest.TestCase):
    def test_caption_is_burned_in_its_window_only(self):
        import burn_captions
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = os.path.join(tmp, "s.mp4"), os.path.join(tmp, "d.mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x334455:s=540x960:d=2",
                            "-pix_fmt", "yuv420p", src], check=True)
            spec = os.path.join(tmp, "c.json")
            font = os.path.join(SK, "video", "doodle", "fonts", "kalam-700.ttf")
            json.dump({"font": font, "captions": [{"from": 0.6, "to": 1.6, "text": "Every support message passes"}]},
                      open(spec, "w"))
            burn_captions.main(src, spec, dst)
            self.assertAlmostEqual(ffprobe_duration(dst), 2.0, delta=0.1)

            def band(t):
                raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", dst, "-frames:v", "1", "-vf",
                                      "crop=540:200:0:100", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                                     capture_output=True).stdout
                return np.frombuffer(raw, np.uint8).astype(float)
            self.assertLess(np.abs(band(0.2) - band(0.2)).mean(), 1)
            self.assertGreater(np.abs(band(1.1) - band(0.2)).mean(), 5)      # caption on
            self.assertLess(np.abs(band(1.9) - band(0.2)).mean(), 2)         # caption gone

    def test_three_line_caption_is_refused(self):
        import burn_captions
        font = os.path.join(SK, "video", "doodle", "fonts", "kalam-700.ttf")
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(SystemExit):
            burn_captions.caption_png("word " * 30, font, 540, os.path.join(tmp, "c.png"))


class DoodleLantern(unittest.TestCase):
    def test_lantern_still_has_ink(self):
        import reel_doodle as D
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "l.png")
            D.still(lambda c, t: c.lantern(960, 300, 400, 0.0), 3.0, out)
            from PIL import Image
            g = np.asarray(Image.open(out).convert("L"), float)
            self.assertGreater((g < 90).mean(), 0.01)


if __name__ == "__main__":
    unittest.main()
