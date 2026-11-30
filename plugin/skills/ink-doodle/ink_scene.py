"""Ink pages: drawings and lettering cued to the dialogue, the pencil at the head of whatever is being drawn.

A page is a list of items, each (kind, start, dur, payload): kind "ink" (strokes from Drawing.place), "text" (lettering
via dl.Canvas.text), "fade" (dim earlier items to 35 % from a time). render_page() writes an H.264 file at 24 fps with
the drawing changing 12 times a second, like the rest of the doodle films.
"""
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import os as _os  # noqa: E402
import sys as _sys  # noqa: E402
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "library"))

import reel_doodle as dl  # noqa: E402
import ink  # noqa: E402

W, H, FPS, DRAW_FPS = 1920, 1080, 24, 12


class Page:
    def __init__(self):
        self.items = []

    def ink(self, drawing, x, y, scale, start, dur, end=None, flip=False):
        self.items.append(("ink", start, dur, end, drawing.place(x, y, scale, flip)))
        return self

    def text(self, x, y, s, start, size=36, color=dl.GRAPHITE, ha="left", light=False, end=None, dur=None):
        self.items.append(("text", start, dur, end, dict(x=x, y=y, s=s, size=size, color=color, ha=ha, light=light)))
        return self

    def peep(self, preset, x, y, height, start, dur=1.2, end=None, flip=False, **over):
        """A cast member (library/cast.py, Open Peeps) with bottom centre at (x, y), `height` px tall, wiped in."""
        import cast
        self.items.append(("peep", start, dur, end, dict(ch=cast.get(preset, **over), x=x, y=y, h=height, flip=flip)))
        return self

    def arrow(self, x0, y0, x1, y1, start, dur=0.5, color=dl.GRAPHITE, end=None, bend=0.0):
        self.items.append(("arrow", start, dur, end, dict(x0=x0, y0=y0, x1=x1, y1=y1, color=color, bend=bend)))
        return self

    def draw(self, ax, t):
        c = dl.Canvas(ax, t)
        head, head_t = None, -1
        for kind, start, dur, end, p in self.items:
            if t < start:
                continue
            if kind == "ink":
                h = ink.animate(ax, p, start, dur, t, end)
                if h is not None and start > head_t:
                    head, head_t = h, start
            elif kind == "peep":
                import peeps
                h = peeps.draw_character(ax, p["ch"], p["x"], p["y"], p["h"], start, dur, t, end, flip=p["flip"])
                if h is not None and start > head_t:
                    head, head_t = h, start
            elif kind == "arrow":
                c.arrow(p["x0"], p["y0"], p["x1"], p["y1"], start, dur, p["color"], 3.0, end, p["bend"])
            else:
                c.text(p["x"], p["y"], p["s"], start, dur=dur, size=p["size"], color=p["color"], ha=p["ha"],
                       light=p["light"], end=end)
        ink.draw_pencil(ax, head)


def render_page(page, seconds, out):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes((0, 0, 1, 1))
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s",
                            f"{W}x{H}", "-r", str(DRAW_FPS), "-i", "-", "-vf", f"fps={FPS}", "-c:v", "libx264",
                            "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for n in range(int(round(seconds * DRAW_FPS))):
        t = n / DRAW_FPS
        ax.clear()
        ax.set_xlim(0, W)
        ax.set_ylim(0, H)
        ax.axis("off")
        ax.imshow(dl.BACKGROUND, extent=(0, W, 0, H), zorder=-1)
        page.draw(ax, t)
        fig.canvas.draw()
        enc.stdin.write(fig.canvas.buffer_rgba().tobytes())
    enc.stdin.close()
    enc.wait()
    plt.close(fig)


def still(page, t, out):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    ax.imshow(dl.BACKGROUND, extent=(0, W, 0, H), zorder=-1)
    page.draw(ax, t)
    fig.savefig(out)
    plt.close(fig)
