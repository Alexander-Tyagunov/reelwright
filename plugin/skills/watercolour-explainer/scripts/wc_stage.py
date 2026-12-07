"""Watercolour stage: composite painted assets (cut by prepare_assets.py) into 1920x1080 frames.

A Stage is declared once per scene (items with start, reveal duration and end) and rendered frame by frame:
- paint-in reveal: a noisy wash front spreads across each item, the way a wet wash blooms over paper;
- characters breathe (a 1% bob), blink on a slow irregular rhythm, switch poses at given times, and can walk;
- lettering in Kalam writes on left to right; UI washes (banner, card, bubble, tick, cross, arrow) are neutral
  paint, tinted per use;
- rubber-stamp verdicts land with a small squash; a gentle camera push-in runs over each scene.

    st = Stage("paper")
    st.sprite("guard/idle", 960, 900, 520, start=0.0, poses=[(3.0, "guard/stamp_red")])
    st.text("BLOCKED?", 960, 140, 64, RED, start=1.0)
    st.render(seconds, "out.mp4")

Assets come from cut_sheets.py: call use(folder) or set REEL_WC_ASSETS. Fonts: REEL_FONTS (Kalam bundled with the
video skill). Only numpy, Pillow and ffmpeg are needed.
"""
import functools
import json
import math
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
_FONTS = os.environ.get("REEL_FONTS", os.path.join(HERE, "..", "..", "video", "doodle", "fonts"))
FONT_B = os.path.join(_FONTS, "kalam-700.ttf")
FONT_R = os.path.join(_FONTS, "kalam-400.ttf")
ASSETS = os.environ.get("REEL_WC_ASSETS", os.path.join(HERE, "assets"))
W, H, FPS = 1920, 1080, 24
INK, RED, GREEN, TEAL, AMBER, CREAM, VIOLET = ("#3b2f26", "#a8432f", "#4f7a4f", "#3f6b73", "#c98a2b", "#f3e6cc",
                                               "#7d6f8f")
MAN = {}


def use(assets_dir):
    """Point the stage at a folder made by cut_sheets.py (manifest.json + PNGs)."""
    global ASSETS
    ASSETS = assets_dir
    MAN.clear()
    MAN.update(json.load(open(os.path.join(assets_dir, "manifest.json"))))
    _asset.cache_clear()
    scaled.cache_clear()


if os.path.exists(os.path.join(ASSETS, "manifest.json")):
    MAN.update(json.load(open(os.path.join(ASSETS, "manifest.json"))))


def rgb(c):
    c = c.lstrip("#")
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float)


@functools.lru_cache(maxsize=None)
def _asset(key):
    return Image.open(os.path.join(ASSETS, MAN[key]["file"])).convert("RGBA")


@functools.lru_cache(maxsize=512)
def scaled(key, scale, flip=False):
    im = _asset(key)
    im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


@functools.lru_cache(maxsize=1)
def paper(seed=7):
    """Warm cold-pressed paper: a cream base, soft blotches and fine grain (numpy and Pillow only)."""
    rng = np.random.default_rng(seed)
    base = np.ones((H, W, 3)) * rgb("#f1e6cf")
    blot = np.asarray(Image.fromarray((rng.random((H // 40, W // 40)) * 255).astype("uint8"))
                      .resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30)), float) / 255
    grain = np.asarray(Image.fromarray((rng.random((H, W)) * 255).astype("uint8"))
                       .filter(ImageFilter.GaussianBlur(0.8)), float) / 255
    yy, xx = np.mgrid[0:H, 0:W]
    vign = np.hypot(xx / W - 0.5, yy / H - 0.5)
    shade = 1 - 0.05 * (blot - 0.5) - 0.06 * (grain - 0.5) - 0.12 * vign ** 2
    return Image.fromarray(np.clip(base * shade[..., None], 0, 255).astype("uint8"), "RGB").convert("RGBA")


@functools.lru_cache(maxsize=256)
def field(w, h, seed, direction="diag"):
    """A reveal field in [0, 1]: low values are painted first. Gradient + blotchy noise."""
    rng = np.random.default_rng(seed)
    small = rng.random((max(2, h // 24), max(2, w // 24)))
    noise = np.asarray(Image.fromarray((small * 255).astype("uint8")).resize((w, h), Image.BICUBIC)
                       .filter(ImageFilter.GaussianBlur(6)), float) / 255
    yy, xx = np.mgrid[0:h, 0:w]
    if direction == "diag":
        g = (xx / max(w - 1, 1) + (1 - yy / max(h - 1, 1))) / 2
    elif direction == "lr":
        g = xx / max(w - 1, 1)
    elif direction == "up":
        g = 1 - yy / max(h - 1, 1)
    else:  # "bloom": from the centre out
        g = np.hypot(xx / max(w - 1, 1) - 0.5, yy / max(h - 1, 1) - 0.5) / 0.71
    f = 0.62 * g + 0.38 * noise
    f = (f - f.min()) / max(f.max() - f.min(), 1e-6)
    return f.astype("float32")


def reveal_mask(w, h, p, seed, direction="diag"):
    if p >= 1:
        return None
    f = field(w, h, seed, direction)
    m = np.clip((p * 1.3 - f) / 0.3, 0, 1)
    return Image.fromarray((m * 255).astype("uint8"), "L")


def ease(p):
    p = min(max(p, 0.0), 1.0)
    return 1 - (1 - p) ** 2


def tinted(img, color, strength=1.0):
    a = np.asarray(img, float)
    lum = a[..., :3].mean(-1, keepdims=True) / 255
    m = lum[a[..., 3] > 20].mean() if (a[..., 3] > 20).any() else 0.7
    col = rgb(color)[None, None, :] * np.clip(lum / max(m, 1e-3), 0.55, 1.35)
    out = a.copy()
    out[..., :3] = np.clip((1 - strength) * a[..., :3] + strength * col, 0, 255)
    return Image.fromarray(out.astype("uint8"), "RGBA")


class Item:
    def __init__(self, start, dur, end, z, seed):
        self.start, self.dur, self.end, self.z, self.seed = start, dur, end, z, seed

    def alpha(self, t, fade=0.4):
        if t < self.start or (self.end is not None and t >= self.end):
            return 0.0
        return 1.0 if self.end is None else min(1.0, (self.end - t) / fade)

    def progress(self, t):
        return ease((t - self.start) / max(self.dur, 1e-6))


class Stage:
    def __init__(self, bg="paper", push=(1.0, 1.035), bg_dim=0.0):
        self.bg, self.push, self.bg_dim = bg, push, bg_dim
        self.items = []
        self._n = 0

    def _add(self, item, draw):
        self._n += 1
        item.order = self._n
        item.draw = draw
        self.items.append(item)
        return self

    # --- painted assets ---------------------------------------------------------------------------------------
    def sprite(self, key, x, foot, height, start, dur=0.9, end=None, flip=False, poses=(), blink=True, bob=True,
               walk=None, z=0, direction="up", anchor="foot"):
        """A cut asset with its bottom centre at (x, foot). height in px applies to the whole sheet cell (512 px), so
        every pose of one character keeps one scale. poses: [(time, key)]. walk: (x1, t0, t1, frames, fps): move to
        x1 between t0 and t1 cycling the given frame keys."""
        it = Item(start, dur, end, z, hash(key) % 997 + int(x))
        cell = 512.0 if MAN[key].get("character") else max(MAN[key]["h"], 1)
        scale = height / cell
        sheet = key.split("/")[0]
        blink_key = {"guard": "guard/blink", "customer": "customer/typing_blink", "conman": "conman/smug_blink",
                     "engineer": "engineer/explain_blink", "bot": "bot/blink"}.get(sheet)
        blink_from = {"guard/idle", "customer/typing", "conman/smug", "engineer/explain", "bot/idle"}

        def draw(canvas, t, a):
            k, xx = key, x
            for pt, pk in poses:
                if t >= pt:
                    k = pk
            if walk:
                x1, t0, t1, frames, fps = walk
                if t0 <= t <= t1:
                    k = frames[int((t - t0) * fps) % len(frames)]
                    xx = x + (x1 - x) * (t - t0) / (t1 - t0)
                elif t > t1:
                    xx = x1
            if blink and blink_key and k in blink_from:
                ph = (t * 1000 + it.seed * 37) % 3900
                if ph < 130:
                    k = blink_key
            m = MAN[k]
            im = scaled(k, round(scale, 4), flip)
            s = 1.0 + (0.008 * math.sin((t + it.seed) * 2.1) if bob and m.get("character") else 0.0)
            if s != 1.0:
                im = im.resize((im.width, max(1, round(im.height * s))), Image.BILINEAR)
            cx = (m.get("cx", 0.0) * scale) * (-1 if flip else 1)
            if anchor == "foot":
                top = foot - im.height - (m.get("foot", 0) * scale if m.get("character") else 0)
            else:
                top = foot - im.height / 2
            left = xx + cx - im.width / 2
            p = it.progress(t)
            mask = reveal_mask(im.width, im.height, p, it.seed, direction)
            paste(canvas, im, left, top, a, mask)
        return self._add(it, draw)

    def needle(self, x, pivot_y, height, start, angle_fn, end=None, dur=0.4, z=1):
        """The gauge needle, rotated about its brass pivot (angle in degrees, 0 = straight up, + = clockwise)."""
        it = Item(start, dur, end, z, 5)
        key = "props-b/gauge_needle"
        im0 = scaled(key, round(height / MAN[key]["h"], 4))
        r = im0.width / 2

        def draw(canvas, t, a):
            ang = angle_fn(t)
            big = Image.new("RGBA", (im0.height * 2, im0.height * 2))
            big.alpha_composite(im0, (round(im0.height - im0.width / 2), round(r)))
            pivot = (im0.height, round(r) + im0.height - r)
            rot = big.rotate(-ang, center=pivot, resample=Image.BICUBIC)
            paste(canvas, rot, x - pivot[0], pivot_y - pivot[1], a * it.progress(t))
        return self._add(it, draw)

    def ui(self, name, x, y, w, h, color, start, dur=0.6, end=None, strength=0.85, z=-1, direction="lr", rot=0,
           keep_aspect=False):
        """A neutral paint piece from the UI sheet (banner, blob, card, bubble, arrow, tick, cross, underline), tinted,
        with its top-left at (x, y)."""
        it = Item(start, dur, end, z, hash(name) % 997 + int(x + y))
        base = _asset(f"ui/{name}")
        if keep_aspect:
            s = min(w / base.width, h / base.height)
            w, h = base.width * s, base.height * s
        im = tinted(base.resize((max(1, round(w)), max(1, round(h))), Image.LANCZOS), color, strength)
        if rot:
            im = im.rotate(rot, expand=True, resample=Image.BICUBIC)

        def draw(canvas, t, a):
            mask = reveal_mask(im.width, im.height, it.progress(t), it.seed, direction)
            paste(canvas, im, x, y, a, mask)
        return self._add(it, draw)

    def arrow(self, x0, y0, x1, y1, color, start, dur=0.5, end=None, thick=110, z=2):
        L = math.hypot(x1 - x0, y1 - y0)
        ang = math.degrees(math.atan2(-(y1 - y0), x1 - x0))
        base = tinted(_asset("ui/arrow").resize((max(1, round(L)), thick), Image.LANCZOS), color, 0.95)
        it = Item(start, dur, end, z, int(x0 + y1))

        def draw(canvas, t, a):
            m = reveal_mask(base.width, base.height, it.progress(t), it.seed, "lr")
            im = base.copy()
            if m is not None:
                im.putalpha(Image.fromarray((np.asarray(im)[..., 3] * (np.asarray(m) / 255)).astype("uint8")))
            r = im.rotate(ang, expand=True, resample=Image.BICUBIC)
            paste(canvas, r, (x0 + x1) / 2 - r.width / 2, (y0 + y1) / 2 - r.height / 2, a)
        return self._add(it, draw)

    def mark(self, kind, x, y, size, color, start, dur=0.35, end=None, z=3):
        """A brush tick or cross centred at (x, y)."""
        base = _asset(f"ui/{kind}")
        s = size / max(base.width, base.height)
        return self.ui(kind, x - base.width * s / 2, y - base.height * s / 2, base.width * s, base.height * s, color,
                       start, dur, end, 0.95, z, "diag")

    def line(self, pts, color, width, start, dur=0.8, end=None, z=3):
        """A hand-painted line through pts (list of (x, y)), revealed left to right, drawn at 2x and smoothed."""
        pts = np.asarray(pts, float)
        x0, y0 = pts.min(0) - width * 2
        x1, y1 = pts.max(0) + width * 2
        w, h = int(x1 - x0) + 1, int(y1 - y0) + 1
        big = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
        d = ImageDraw.Draw(big)
        c = tuple(int(v) for v in rgb(color)) + (235,)
        q = [((x - x0) * 2, (y - y0) * 2) for x, y in pts]
        d.line(q, fill=c, width=int(width * 2), joint="curve")
        for x, y in q[:: max(1, len(q) - 1)]:
            d.ellipse((x - width, y - width, x + width, y + width), fill=c)
        im = big.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
        it = Item(start, dur, end, z, int(x0))

        def draw(canvas, t, a):
            p = it.progress(t)
            mask = None
            if p < 1:
                xx = np.arange(im.width)[None, :] / im.width
                m = np.clip((p * 1.1 - xx) / 0.1, 0, 1) * np.ones((im.height, 1))
                mask = Image.fromarray((m * 255).astype("uint8"), "L")
            paste(canvas, im, x0, y0, a, mask)
        return self._add(it, draw)

    def backdrop(self, key, start, dur=0.9, end=None, z=-5, dim=0.0):
        """A full-frame painted scene shown for part of a stage (blooms in from the centre)."""
        im = _asset(key).resize((W, H), Image.LANCZOS)
        if dim:
            im = Image.blend(im, paper(), dim)
        it = Item(start, dur, end, z, 11)

        def draw(canvas, t, a):
            paste(canvas, im, 0, 0, a, reveal_mask(W // 4, H // 4, it.progress(t), 11, "bloom") and
                  reveal_mask(W // 4, H // 4, it.progress(t), 11, "bloom").resize((W, H), Image.BILINEAR))
        return self._add(it, draw)

    # --- lettering -----------------------------------------------------------------------------------------------
    def text(self, s, x, y, size, color=INK, start=0.0, dur=None, end=None, align="center", bold=True, z=4,
             max_w=None):
        font = ImageFont.truetype(FONT_B if bold else FONT_R, size)
        lines = s.split("\n")
        if max_w:
            wrapped = []
            for para in lines:
                words, cur = para.split(" "), ""
                for wd in words:
                    trial = (cur + " " + wd) if cur else wd
                    if font.getlength(trial) > max_w and cur:
                        wrapped.append(cur)
                        cur = wd
                    else:
                        cur = trial
                wrapped.append(cur)
            lines = wrapped
        lh = int(size * 1.18)
        tw = int(max(font.getlength(ln) for ln in lines)) + 8
        im = Image.new("RGBA", (tw, lh * len(lines) + int(size * 0.35)), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for i, ln in enumerate(lines):
            lx = {"center": (tw - font.getlength(ln)) / 2, "left": 4, "right": tw - font.getlength(ln) - 4}[align]
            d.text((lx, i * lh), ln, font=font, fill=tuple(int(v) for v in rgb(color)) + (255,))
        dur = dur if dur is not None else min(1.2, 0.25 + 0.035 * len(s))
        it = Item(start, dur, end, z, len(s))
        left = {"center": x - tw / 2, "left": x, "right": x - tw}[align]

        def draw(canvas, t, a):
            p = it.progress(t)
            mask = None
            if p < 1:
                xx = np.arange(im.width)[None, :] / im.width
                m = np.clip((p * 1.15 - xx) / 0.15, 0, 1) * np.ones((im.height, 1))
                mask = Image.fromarray((m * 255).astype("uint8"), "L")
            paste(canvas, im, left, y, a, mask)
        return self._add(it, draw)

    def stamp(self, word, x, y, color, start, end=None, size=64, angle=-8, z=6):
        """A rubber-stamp verdict that lands at (x, y) with a squash."""
        font = ImageFont.truetype(FONT_B, size)
        tw = int(font.getlength(word))
        pad = int(size * 0.35)
        im = Image.new("RGBA", (tw + 2 * pad, int(size * 1.25) + pad), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c = tuple(int(v) for v in rgb(color))
        d.rounded_rectangle((3, 3, im.width - 4, im.height - 4), radius=int(size * 0.18), outline=c + (255,),
                            width=max(3, size // 14))
        d.text((pad, pad * 0.35), word, font=font, fill=c + (255,))
        rng = np.random.default_rng(len(word) + int(x))
        a = np.asarray(im).copy()
        speck = np.asarray(Image.fromarray((rng.random(a.shape[:2]) * 255).astype("uint8"))
                           .filter(ImageFilter.GaussianBlur(1.2)), float) / 255
        a[..., 3] = (a[..., 3] * np.clip(0.55 + speck * 0.9, 0, 1)).astype("uint8")
        im = Image.fromarray(a, "RGBA").rotate(angle, expand=True, resample=Image.BICUBIC)
        it = Item(start, 0.14, end, z, 1)

        def draw(canvas, t, al):
            p = (t - start) / 0.14
            s = 1.0 if p >= 1 else 1.35 - 0.35 * ease(p)
            j = im if s == 1.0 else im.resize((round(im.width * s), round(im.height * s)), Image.BILINEAR)
            paste(canvas, j, x - j.width / 2, y - j.height / 2, al * (min(1, p * 2) if p < 1 else 1))
        return self._add(it, draw)

    def people_grid(self, x0, y0, cols, rows, gap, height, start, per=0.012, marked=(), mark_at=None, end=None,
                    unmark=(), unmark_at=None, seed=3):
        """A grid of crowd figures (100 customers), crosses on the marked ones."""
        keys = [k for k in MAN if k.startswith("crowd/p")]
        rng = np.random.default_rng(seed)
        order = rng.integers(0, len(keys), cols * rows)
        for i in range(cols * rows):
            cx, fy = x0 + (i % cols) * gap, y0 + (i // cols) * gap
            self.sprite(keys[order[i]], cx, fy, height, start + i * per, 0.35, end, blink=False, bob=False,
                        flip=bool(i % 3 == 1), z=1)
        if mark_at is not None:
            for j, i in enumerate(marked):
                cx, fy = x0 + (i % cols) * gap, y0 + (i // cols) * gap
                gone = unmark_at if i in unmark else None
                e = min(x for x in (end, gone) if x is not None) if (end or gone) else None
                self.mark("cross", cx, fy - height * 0.45, gap * 0.72, RED, mark_at + 0.03 * j, 0.2, e, z=5)
        return self

    # --- frames -------------------------------------------------------------------------------------------------
    def frame(self, t, seconds):
        if self.bg == "paper":
            canvas = paper().copy()
        else:
            bg = _asset(self.bg).resize((W, H), Image.LANCZOS)
            canvas = bg.copy()
            if self.bg_dim:
                canvas = Image.blend(canvas, paper(), self.bg_dim)
        for it in sorted(self.items, key=lambda i: (i.z, i.order)):
            a = it.alpha(t)
            if a > 0:
                it.draw(canvas, t, a)
        z0, z1 = self.push
        z = z0 + (z1 - z0) * min(1.0, t / max(seconds, 1e-6))
        if abs(z - 1) > 1e-4:
            cw, ch = W / z, H / z
            canvas = canvas.crop(((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)).resize((W, H),
                                                                                                    Image.BILINEAR)
        return canvas.convert("RGB")

    def still(self, t, out, seconds=None):
        self.frame(t, seconds or max(t, 1)).save(out)

    def render(self, seconds, out):
        n = int(round(seconds * FPS))
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                              "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(self.frame(i / FPS, seconds).tobytes())
        p.stdin.close()
        p.wait()


def paste(canvas, im, left, top, alpha=1.0, mask=None):
    if alpha <= 0:
        return
    a = np.asarray(im)[..., 3].astype("float32")
    if mask is not None:
        a = a * (np.asarray(mask, "float32") / 255)
    if alpha < 1:
        a = a * alpha
    if mask is not None or alpha < 1:
        im = im.copy()
        im.putalpha(Image.fromarray(a.astype("uint8")))
    lx, ty = int(round(left)), int(round(top))
    # clip to the canvas
    x0, y0 = max(0, -lx), max(0, -ty)
    x1, y1 = min(im.width, canvas.width - lx), min(im.height, canvas.height - ty)
    if x1 <= x0 or y1 <= y0:
        return
    if (x0, y0, x1, y1) != (0, 0, im.width, im.height):
        im = im.crop((x0, y0, x1, y1))
    canvas.alpha_composite(im, (lx + x0, ty + y0))
