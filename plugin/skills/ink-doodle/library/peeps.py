"""Open Peeps characters (hand-drawn by Pablo Stanley, CC0) composed and recoloured for the ink house style.

A character is body + hair + face (+ beard, accessory), placed with the Open Peeps builder's own offsets so heads
sit on necks and hands hold their props (coffee, paper, laptop). Rendered as filled shapes: the outline role is the
pen ink, skin and clothes take the film's muted palette.

    from peeps import character, draw_character
    ch = character(body="Coffee", hair="Bun", face="Smile", accessory="Glasses")
    draw_character(ax, ch, x, y, height_px, start, dur, t)   # revealed like ink
"""
import functools
import json
import os

import numpy as np
from matplotlib.path import Path
from matplotlib.patches import PathPatch
from matplotlib.transforms import Affine2D

HERE = os.path.dirname(os.path.abspath(__file__))
INK = "#2f2a26"
PALETTE = {"outlineColor": INK, "skinColor": "#f3dcc4", "paper": "#fbf6ea", "hairColor": INK,
           "topColor": "#c9d6e8", "jacketColor": "#b9c7a5", "pantsColor": "#c9d6e8", "shoesColor": "#fbf6ea",
           "cupColor": "#c08a4f", "accessoryColor": INK, "beardColor": INK, "faceColor": INK,
           "blazerColor": "#b9c7a5", "pocketColor": "#fbf6ea", "paperColor": "#fbf6ea", "computerColor": "#8a8178",
           "capColor": "#c9d6e8", "beanieColor": "#c9d6e8", "hijabColor": "#b9c7a5", "turbanColor": "#e8c48a",
           "clipColor": "#b4432e", "frameColor": INK, "knifeColor": "#8a8178"}


@functools.lru_cache(maxsize=1)
def data():
    return json.load(open(os.path.join(HERE, "peeps.json")))


def catalogue():
    """Names per part category: body (half-length poses, some holding coffee, paper, a laptop), hair, face,
    beard, accessory."""
    return {k: sorted(v) for k, v in data()["parts"].items()}


def character(body="Tee", hair="Short", face="Smile", beard=None, accessory=None, colors=None):
    """A character as a list of (Path, colour) in Effigy coordinates (y down, about 940 x 1130)."""
    D = data()
    lay, parts = D["layout"], D["parts"]
    pal = dict(PALETTE, **(colors or {}))
    hs = lay["head_shift"].get(body, [0, 0])
    out = []

    def add(cat, name, base, extra=(0, 0)):
        if not name:
            return
        p = parts[cat][name]
        tx, ty = base[0] + extra[0], base[1] + extra[1]
        for s in p["shapes"]:
            role = s["role"]
            col = role.split(":", 1)[1] if role.startswith("literal:") else pal.get(role, INK)
            v = np.asarray(s["v"], float).reshape(-1, 2)
            path = Path(v, s["c"]).transformed(Affine2D().translate(tx, ty))
            out.append((path, col))

    add("body", body, lay["body"])
    head_extra = hs
    add("hair", hair, lay["hair"], np.add(lay["hair_shift"].get(hair, [0, 0]), head_extra))
    add("face", face, lay["face"], head_extra)
    add("beard", beard, lay["beard"], head_extra)
    add("accessory", accessory, lay["accessory"], head_extra)
    return out


def bbox(ch):
    v = np.vstack([p.vertices for p, _ in ch])
    return v.min(0), v.max(0)


CLOTH = CLOTH_COLOURS = {"#c9d6e8", "#b9c7a5", "#e8c48a"}       # garment washes that take the house hatching


def _house_hatch(ax, tp, a, zorder, flip):
    """The house pen over library art: thin 45-degree hatching on the shadow side of each garment, the same mark
    as the bespoke drawings (ink.hatch), so library characters sit in the film's world."""
    v = tp.vertices
    (x0, y0), (x1, y1) = v.min(0), v.max(0)
    w, h = x1 - x0, y1 - y0
    if w < 8 or h < 8:
        return
    b0, b1 = (x0, x0 + 0.42 * w) if flip else (x1 - 0.42 * w, x1)      # the side away from the light
    gap = max(4.0, h / 40)
    clipper = PathPatch(tp, transform=ax.transData, facecolor="none", edgecolor="none")
    ax.add_patch(clipper)
    for c in np.arange(b0 - h, b1, gap):                                 # lines y - y0 = x - c, kept inside the band
        xa, xb = max(b0, c), min(b1, c + h)
        if xb - xa < 2:
            continue
        ln, = ax.plot([xa, xb], [y0 + xa - c, y0 + xb - c], color=INK, lw=0.7, alpha=0.55 * a, zorder=zorder,
                      solid_capstyle="round")
        ln.set_clip_path(clipper)


def draw_character(ax, ch, x, y, height, start=0.0, dur=1.0, t=10.0, end=None, fade=0.4, flip=False, zorder=2,
                   house=True):
    """Draw with bottom centre at (x, y) on a y-up page, `height` px tall, revealed by a top-to-bottom wipe over
    `dur` (the whiteboard 'draw-in' for finished art) and faded out before `end`. Returns the pencil position while
    drawing, else None."""
    from matplotlib.patches import Rectangle
    if t < start:
        return None
    a = 1.0 if end is None else float(np.clip((end - t) / fade, 0, 1))
    if a <= 0:
        return None
    (x0, y0), (x1, y1) = bbox(ch)
    s = height / (y1 - y0)
    w = (x1 - x0) * s
    T = Affine2D().translate(-(x0 + x1) / 2, -y1).scale(-s if flip else s, -s).translate(x, y)
    p = 1.0 if t >= start + dur else float(np.clip((t - start) / max(dur, 1e-6), 0, 1))
    top = y + height
    sweep = top - p * height
    clip = None
    if p < 1:
        clip = Rectangle((x - w, sweep), 2 * w, height + 10, transform=ax.transData)
    for path, col in ch:                          # the artist's own layer order (hair silhouette under the face)
        tp = path.transformed(T)
        patch = PathPatch(tp, facecolor=col, edgecolor="none", alpha=a, zorder=zorder)
        ax.add_patch(patch)
        if clip is not None:
            patch.set_clip_path(clip)
        if house and col in CLOTH and p >= 1:     # hatching comes last, after the wipe, as in the bespoke art
            _house_hatch(ax, tp, a, zorder, flip)
    if p < 1:
        rows = 7                                  # the pencil scribbles left-right as the wipe comes down
        ph = (p * rows) % 1.0
        xx = x - w / 2 + w * (ph if int(p * rows) % 2 == 0 else 1 - ph)
        return (xx, sweep)
    return None
