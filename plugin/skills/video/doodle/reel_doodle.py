"""Doodle library (reelwright): pencil strokes that draw themselves on cream paper, hand lettering, simple animated plots.

A scene is a function draw(c, t) that calls the canvas helpers with start times; render() writes it to video.
Drawings change 12 times a second (on twos at 24 fps), like the channel's stop-motion films.
"""
import os
import subprocess

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

W, H, FPS, DRAW_FPS = 1920, 1080, 24, 12
GRAPHITE, RED, GREEN, BLUE, PAPER = "#3b3631", "#b4432e", "#3d7a4f", "#2f4f8a", "#f2e9d6"
FONT_DIR = os.environ.get("REEL_DOODLE_FONTS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts"))
FONT = os.path.join(FONT_DIR, "kalam-700.ttf")
FONT_LIGHT = os.path.join(FONT_DIR, "kalam-400.ttf")
font_manager.fontManager.addfont(FONT)
font_manager.fontManager.addfont(FONT_LIGHT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()


def ease(t):
    """Smoothstep of t clipped to 0..1."""
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def paper(seed=3):
    """A cream paper texture as an RGB array."""
    r = np.random.default_rng(seed)
    base = np.array(matplotlib.colors.to_rgb(PAPER))
    grain = r.normal(0, 0.016, (H, W, 1))
    fibre = np.cumsum(r.normal(0, 0.004, (H, W, 1)), axis=1) * 0.05
    vig = 1 - 0.09 * ((np.linspace(-1, 1, W)[None, :, None] ** 2) + (np.linspace(-1, 1, H)[:, None, None] ** 2))
    return np.clip((base + grain + fibre) * vig, 0, 1)


BACKGROUND = paper()


class Canvas:
    """The drawing surface for one frame at time t (seconds)."""

    def __init__(self, ax, t, seed=1):
        self.ax, self.t = ax, t
        self.r = np.random.default_rng(seed)

    def p(self, start, dur):
        """Eased progress of a beat."""
        return ease((self.t - start) / max(dur, 1e-6))

    def on(self, start, end=None):
        """True while a beat is on screen."""
        return self.t >= start and (end is None or self.t < end)

    def alpha(self, start, end=None, fade=0.4):
        """Opacity: fades out over `fade` seconds before `end`."""
        if self.t < start:
            return 0.0
        if end is None:
            return 1.0
        return float(np.clip((end - self.t) / fade, 0.0, 1.0))

    def stroke(self, xs, ys, start, dur, color=GRAPHITE, lw=2.4, end=None, alpha=1.0):
        """Draw a polyline progressively, with a faint second pencil pass."""
        a = self.alpha(start, end) * alpha
        n = int(len(xs) * self.p(start, dur))
        if n < 2 or a <= 0:
            return
        xs, ys = np.asarray(xs)[:n], np.asarray(ys)[:n]
        self.ax.plot(xs, ys, color=color, lw=lw, alpha=0.88 * a, solid_capstyle="round", solid_joinstyle="round")
        self.ax.plot(xs + 0.8, ys - 0.6, color=color, lw=lw * 0.45, alpha=0.32 * a)

    def text(self, x, y, s, start, dur=None, size=40, color=GRAPHITE, ha="left", va="center", end=None,
             light=False, rotation=0):
        """Write text left to right like a pen."""
        a = self.alpha(start, end)
        dur = dur if dur is not None else 0.045 * len(s) + 0.2
        prog = self.p(start, dur)
        if prog <= 0 or a <= 0:
            return
        art = self.ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va, alpha=a, rotation=rotation,
                           fontproperties=font_manager.FontProperties(fname=FONT_LIGHT if light else FONT, size=size))
        if prog < 1:
            bb = art.get_window_extent(self.ax.figure.canvas.get_renderer())
            clip = Rectangle((bb.x0 - 6, bb.y0 - 40), (bb.width + 12) * prog, bb.height + 80, transform=None, visible=False)
            self.ax.add_patch(clip)
            art.set_clip_path(clip)

    def loop(self, cx, cy, rx, ry=None, start=0.0, dur=0.6, color=GRAPHITE, lw=2.4, end=None, seed=0):
        """A hand-drawn ellipse that overshoots its start."""
        ry = rx if ry is None else ry
        g = np.random.default_rng(seed)
        a0 = g.uniform(0, 2 * np.pi)
        a = np.linspace(a0, a0 + 2.12 * np.pi, 70)
        k = 1 + 0.05 * np.sin(3 * a + g.uniform(0, 6))
        self.stroke(cx + rx * k * np.cos(a), cy + ry * k * np.sin(a), start, dur, color, lw, end)

    def line(self, x0, y0, x1, y1, start, dur=0.35, color=GRAPHITE, lw=2.4, end=None, seed=0, wobble=1.2):
        """A hand-drawn straight line."""
        g = np.random.default_rng(seed)
        n = max(8, int(np.hypot(x1 - x0, y1 - y0) / 12))
        u = np.linspace(0, 1, n)
        off = np.sin(u * np.pi) * g.uniform(-wobble, wobble) * 2
        nx, ny = -(y1 - y0), (x1 - x0)
        ln = np.hypot(nx, ny) + 1e-9
        self.stroke(x0 + (x1 - x0) * u + off * nx / ln, y0 + (y1 - y0) * u + off * ny / ln, start, dur, color, lw, end)

    def box(self, x, y, w, h, start, dur=0.8, color=GRAPHITE, lw=2.4, end=None, seed=0):
        """A hand-drawn rectangle (x, y = bottom left)."""
        pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y + 2)]
        for i in range(4):
            self.line(*pts[i], *pts[i + 1], start + dur * i / 4, dur / 4, color, lw, end, seed + i)

    def arrow(self, x0, y0, x1, y1, start, dur=0.4, color=GRAPHITE, lw=2.4, end=None, bend=0.0, seed=0):
        """A hand-drawn arrow, optionally bent."""
        u = np.linspace(0, 1, 30)
        mx, my = (x0 + x1) / 2 - bend * (y1 - y0), (y0 + y1) / 2 + bend * (x1 - x0)
        xs = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * mx + u ** 2 * x1
        ys = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * my + u ** 2 * y1
        self.stroke(xs, ys, start, dur, color, lw, end)
        ang = np.arctan2(ys[-1] - ys[-4], xs[-1] - xs[-4])
        for s in (2.6, -2.6):
            self.line(x1, y1, x1 + 22 * np.cos(ang + s), y1 + 22 * np.sin(ang + s), start + dur, 0.12, color, lw, end, seed)

    def cross(self, cx, cy, r, start, dur=0.25, color=RED, lw=3.0, end=None, seed=0):
        """A quick red cross."""
        self.line(cx - r, cy + r, cx + r, cy - r, start, dur / 2, color, lw, end, seed, 0.6)
        self.line(cx + r, cy + r, cx - r, cy - r, start + dur / 2, dur / 2, color, lw, end, seed + 1, 0.6)

    def tick(self, cx, cy, r, start, dur=0.25, color=GREEN, lw=3.2, end=None, seed=0):
        """A quick tick."""
        self.stroke([cx - r, cx - r * 0.25, cx + r], [cy, cy - r * 0.7, cy + r * 0.9], start, dur, color, lw, end)

    def bubble(self, x, y, w, h, start, side="left", dur=0.7, color=GRAPHITE, end=None, seed=0):
        """A chat bubble with a tail (x, y = bottom left)."""
        self.box(x, y, w, h, start, dur, color, 2.4, end, seed)
        tx = x + 40 if side == "left" else x + w - 40
        d = -1 if side == "left" else 1
        self.stroke([tx, tx + d * 10, tx + d * 30], [y, y - 34, y], start + dur, 0.2, color, 2.4, end)

    def stamp(self, cx, cy, word, start, color=RED, size=40, angle=-8, end=None):
        """A rubber-stamp impression that lands at once (one drawing)."""
        if not self.on(start, end):
            return
        a = self.alpha(start, end)
        self.ax.text(cx, cy, word, fontsize=size, color=color, ha="center", va="center", rotation=angle, alpha=0.85 * a,
                     fontweight="bold", bbox=dict(boxstyle="round,pad=0.25", fc="none", ec=color, lw=3, alpha=0.85 * a))

    def _fill(self, xs, ys, color, alpha, start, end, z=1):
        """A flat fill that fades in once its outline is drawn."""
        a = self.alpha(start, end) * float(np.clip((self.t - start) / 0.3, 0, 1)) * alpha
        if a > 0:
            self.ax.fill(xs, ys, color=color, alpha=a, lw=0, zorder=z)

    def lantern(self, cx, cy, s, start, dur=1.6, end=None, eyes="open", glow=0.0, needle=0.0):
        """The guard as a doodle of the Short's lantern (cx, cy = foot centre, s = height): plinth, dark frame with a
        glowing paper panel, hipped roof with a hanger ring, a dial with a red needle (needle: 0..1 of a half turn),
        two big eyes, and two wire arms holding stamps (red rubber left = blocked, green right = allowed)."""
        if not self.on(start, end):
            return
        A = lambda: self.alpha(start, end)
        w = s * 0.36
        x0, x1 = cx - w / 2, cx + w / 2
        yb, yt = cy + s * 0.05, cy + s * 0.70          # body
        f = w * 0.11                                   # frame width
        d = dur
        # plinth
        self.box(cx - w * 0.62, cy, w * 1.24, s * 0.05, start, d * 0.12, GRAPHITE, 2.4, end, 21)
        self._fill([cx - w * 0.62, cx + w * 0.62, cx + w * 0.62, cx - w * 0.62], [cy, cy, yb, yb], "#5a4a3c", 0.55,
                   start + d * 0.12, end)
        # body: dark frame, glowing panel
        self.box(x0, yb, w, yt - yb, start + d * 0.1, d * 0.2, GRAPHITE, 2.8, end, 22)
        self.box(x0 + f, yb + f, w - 2 * f, yt - yb - 2 * f, start + d * 0.25, d * 0.15, GRAPHITE, 1.8, end, 23)
        t1 = start + d * 0.4
        for bx, by, bw2, bh2 in ((x0, yb, f, yt - yb), (x1 - f, yb, f, yt - yb), (x0, yb, w, f), (x0, yt - f, w, f)):
            self._fill([bx, bx + bw2, bx + bw2, bx], [by, by, by + bh2, by + bh2], "#2b2730", 0.9, t1, end)
        self._fill([x0 + f, x1 - f, x1 - f, x0 + f], [yb + f, yb + f, yt - f, yt - f], "#fbf3df", 0.95, t1, end)
        if glow > 0:
            for k, r in enumerate((1.5, 1.25, 1.05)):
                self._fill([cx - w * r / 2, cx + w * r / 2, cx + w * r / 2, cx - w * r / 2],
                           [yb - 6 * k, yb - 6 * k, yt + 8 * k, yt + 8 * k], "#f6d98a", 0.10 * glow, t1, end, 0)
        # roof: hipped, overhanging, filled dark, hanger ring on top
        ry0, ry1 = yt, yt + s * 0.14
        xs = [cx - w * 0.72, cx - w * 0.22, cx + w * 0.22, cx + w * 0.72, cx - w * 0.72]
        ys = [ry0, ry1, ry1, ry0, ry0]
        self.stroke(xs, ys, start + d * 0.4, d * 0.2, GRAPHITE, 2.8, end)
        self.stroke([cx - w * 0.22, cx, cx + w * 0.22], [ry1, ry1 + s * 0.035, ry1], start + d * 0.55, d * 0.08,
                    GRAPHITE, 2.4, end)
        self._fill(xs[:4] + [cx], ys[:4] + [ry0], "#2b2730", 0.88, start + d * 0.6, end)
        self._fill([cx - w * 0.22, cx, cx + w * 0.22], [ry1, ry1 + s * 0.035, ry1], "#2b2730", 0.88, start + d * 0.6, end)
        self.loop(cx, ry1 + s * 0.06, s * 0.02, start=start + d * 0.62, dur=d * 0.1, lw=2.0, end=end, seed=24)
        # dial with ticks and a red needle
        dcx, dcy, dr = cx, yb + (yt - yb) * 0.72, w * 0.21
        self.loop(dcx, dcy, dr, start=start + d * 0.62, dur=d * 0.12, lw=2.0, end=end, seed=25)
        if self.t >= start + d * 0.74 and A() > 0:
            for k in range(12):
                ang = k * np.pi / 6
                self.ax.plot([dcx + dr * 0.78 * np.cos(ang), dcx + dr * 0.92 * np.cos(ang)],
                             [dcy + dr * 0.78 * np.sin(ang), dcy + dr * 0.92 * np.sin(ang)], color=GRAPHITE, lw=1.2,
                             alpha=0.8 * A())
            ang = np.pi / 2 - needle * np.pi
            self.ax.plot([dcx, dcx + dr * 0.75 * np.cos(ang)], [dcy, dcy + dr * 0.75 * np.sin(ang)], color=RED, lw=2.6,
                         alpha=A(), solid_capstyle="round")
        # eyes
        if self.t >= start + d * 0.78 and A() > 0:
            ey = yb + (yt - yb) * 0.34
            for ex in (cx - w * 0.15, cx + w * 0.15):
                if eyes == "happy":
                    q = np.linspace(0, np.pi, 14)
                    self.ax.plot(ex + w * 0.06 * np.cos(q), ey - 3 + w * 0.045 * np.sin(q), color=GRAPHITE, lw=2.6,
                                 alpha=A())
                else:
                    self.ax.add_patch(matplotlib.patches.Ellipse((ex, ey), w * 0.1, w * 0.13, color=GRAPHITE, alpha=A()))
                    self.ax.add_patch(matplotlib.patches.Ellipse((ex + w * 0.02, ey + w * 0.03), w * 0.03, w * 0.035,
                                                                 color="#fbf3df", alpha=A()))
        # wire arms with stamps
        for side, rubber in ((-1, RED), (1, GREEN)):
            sx = cx + side * w * 0.5
            hx = cx + side * w * 0.92
            q = np.linspace(0, 1, 20)
            self.stroke(sx + (hx - sx) * q, yt - s * 0.04 + s * 0.08 * np.sin(q * np.pi * 0.8), start + d * 0.8,
                        d * 0.1, GRAPHITE, 1.8, end)
            top = yt - s * 0.04 + s * 0.08 * np.sin(np.pi * 0.8)
            self.stroke([hx, hx], [top, yb + (yt - yb) * 0.42], start + d * 0.88, d * 0.05, GRAPHITE, 1.2, end)
            bw, bh = w * 0.26, s * 0.06
            by = yb + (yt - yb) * 0.42 - bh
            self.box(hx - bw / 2, by, bw, bh, start + d * 0.9, d * 0.08, GRAPHITE, 2.0, end, 26 + side)
            self._fill([hx - bw / 2, hx + bw / 2, hx + bw / 2, hx - bw / 2], [by, by, by + bh, by + bh], "#e9dcc4", 0.9,
                       start + d * 0.95, end)
            self._fill([hx - bw / 2, hx + bw / 2, hx + bw / 2, hx - bw / 2], [by, by, by + bh * 0.28, by + bh * 0.28],
                       rubber, 0.85, start + d * 0.95, end)

    def dots(self, x0, y0, cols, rows, gap, r, start, per=0.012, marked=(), mark_at=None, unmark=(), unmark_at=None,
             end=None, seed=0):
        """A grid of hand-drawn circles drawn one by one; `marked` indices get red crosses at mark_at; `unmark` lose
        theirs at unmark_at."""
        for i in range(cols * rows):
            cx, cy = x0 + (i % cols) * gap, y0 - (i // cols) * gap
            self.loop(cx, cy, r, start=start + i * per, dur=0.3, end=end, seed=seed + i, lw=2.0)
            if i in marked and mark_at is not None:
                gone = unmark_at is not None and i in unmark and self.t >= unmark_at
                if not gone:
                    self.cross(cx, cy, r * 0.7, mark_at + 0.03 * list(marked).index(i), 0.12, RED, 2.6, end, seed + i)


def render(draw, seconds, out, seed=1):
    """Render draw(c, t) for `seconds` to an H.264 file at 24 fps, drawings changing 12 times a second."""
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes((0, 0, 1, 1))
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                            "-r", str(DRAW_FPS), "-i", "-", "-vf", f"fps={FPS}", "-c:v", "libx264", "-preset", "veryfast",
                            "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for n in range(int(round(seconds * DRAW_FPS))):
        t = n / DRAW_FPS
        ax.clear()
        ax.set_xlim(0, W)
        ax.set_ylim(0, H)
        ax.axis("off")
        ax.imshow(BACKGROUND, extent=(0, W, 0, H), zorder=-1)
        draw(Canvas(ax, t, seed), t)
        fig.canvas.draw()
        enc.stdin.write(fig.canvas.buffer_rgba().tobytes())
    enc.stdin.close()
    enc.wait()
    plt.close(fig)


def still(draw, t, out):
    """One frame at time t as a PNG (for checking layouts)."""
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    ax.imshow(BACKGROUND, extent=(0, W, 0, H), zorder=-1)
    draw(Canvas(ax, t, 1), t)
    fig.savefig(out, dpi=100)
    plt.close(fig)
