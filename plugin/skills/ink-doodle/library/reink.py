"""Re-inking: turn library art into drawings in the house pen, the way a studio inker redraws a reference.

Open Peeps draws with a fat brush; the house style is a fine pen with two passes and hatching. Re-inking keeps the
reference's pose and contact points (hands on props, heads on necks) and replaces the mark-making:
  1. rasterize the reference's ink shapes,
  2. split them into masses (hair, black clothes: thicker than a brush line) and lines,
  3. thin the lines to their centre (skeleton) and trace them into polylines,
  4. redraw the polylines with ink.Drawing (wobble, a second pass on long contours), masses as solid ink, and the
     colour shapes as washes underneath.
The result is an ink.Drawing: it animates stroke by stroke with the pencil like every bespoke drawing.
"""
import numpy as np
from matplotlib.path import Path
from scipy import ndimage
from skimage.morphology import skeletonize

import peeps
from ink import Drawing, INK

RES = 900          # raster height in px for tracing


def _raster(paths, T, shape):
    """Fill paths with matplotlib's own renderer (the artist's fill rule: overlapping brush strokes stay solid,
    cut-outs stay open) into a boolean image, row 0 at the top."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch
    h, w = shape
    fig = plt.figure(figsize=(w / 100, h / 100), dpi=100)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, w); ax.set_ylim(h, 0); ax.axis("off")
    for p in paths:
        ax.add_patch(PathPatch(p.transformed(T), facecolor="black", edgecolor="none", antialiased=False))
    fig.canvas.draw()
    img = np.asarray(fig.canvas.buffer_rgba())[..., 0] < 128
    plt.close(fig)
    return img


def _trace(skel):
    """Skeleton pixels -> polylines, walking from ends and junctions."""
    ys, xs = np.nonzero(skel)
    on = set(zip(ys.tolist(), xs.tolist()))
    nb = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

    def nbrs(p):
        return [(p[0] + a, p[1] + b) for a, b in nb if (p[0] + a, p[1] + b) in on]

    deg = {p: len(nbrs(p)) for p in on}
    seen_edges = set()
    lines = []
    starts = [p for p in on if deg[p] != 2] + [p for p in on if deg[p] == 2]
    for s in starts:
        for n in nbrs(s):
            e = frozenset((s, n))
            if e in seen_edges:
                continue
            line = [s, n]
            seen_edges.add(e)
            prev, cur = s, n
            while deg.get(cur, 0) == 2:
                nxt = [q for q in nbrs(cur) if q != prev]
                if not nxt:
                    break
                e = frozenset((cur, nxt[0]))
                if e in seen_edges:
                    break
                seen_edges.add(e)
                line.append(nxt[0])
                prev, cur = cur, nxt[0]
            lines.append(np.array(line, float))
    return [l for l in lines if len(l) >= 4]


def _simplify(pl, step=3):
    return pl[::step] if len(pl) > 2 * step else pl


def reink(ch, seed=1, mass_px=None, wash_alpha=0.8, flip_light=False):
    """A peeps character (peeps.character) as an ink.Drawing in 100-unit space (origin bottom centre)."""
    from matplotlib.transforms import Affine2D
    (x0, y0), (x1, y1) = peeps.bbox(ch)
    s = RES / (y1 - y0)
    W = int((x1 - x0) * s) + 4
    T = Affine2D().translate(-x0, -y0).scale(s).translate(2, 2)
    shape = (RES + 4, W)
    ink_paths = [p for p, c in ch if c == peeps.INK]
    img = _raster(ink_paths, T, shape)
    dist = ndimage.distance_transform_edt(img)
    mass_px = mass_px or RES * 0.012
    core = dist > mass_px
    mass = ndimage.binary_dilation(core, iterations=int(mass_px)) & img
    # small compact blobs (pupils, nostrils, buttons) stay solid dots, not scribbles
    lab, n = ndimage.label(img)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if max(hh, ww) < RES * 0.03 and min(hh, ww) > RES * 0.006:
            mass[sl] |= lab[sl] == i
    lines = img & ~mass
    lines = ndimage.binary_opening(lines, iterations=1) | (lines & (dist > 1))
    skel = skeletonize(lines)
    polylines = _trace(skel)
    # map raster (x right, y down) -> 100-unit space (y up, origin bottom centre)
    k = 100.0 / RES

    def to_units(pl):
        return np.column_stack([(pl[:, 1] - W / 2) * k, (RES + 2 - pl[:, 0]) * k])

    d = Drawing(seed)
    # lines, longest first (silhouette before details); long ones get the pen's second pass
    polylines.sort(key=lambda pl: -len(pl))
    for i, pl in enumerate(polylines):
        u = to_units(_simplify(pl))
        if len(u) < 2:
            continue
        if len(pl) > RES * 0.25:
            d.outline(u[:, 0], u[:, 1], INK, wob=0.25, lw=2.2)
        else:
            d.path(u[:, 0], u[:, 1], 1.7 if len(pl) > RES * 0.05 else 1.4, INK, "detail", wob=0.2)
    # masses (hair, dark clothes) as solid ink, drawn after the lines like a brush fill
    # colour washes after the lines in time (they still sit under all line work): the reference's colour shapes
    for p, c in ch:
        if c != peeps.INK:
            tp = p.transformed(T)
            for poly in tp.to_polygons():
                if len(poly) > 2:
                    u = np.column_stack([(poly[:, 0] - W / 2) * k, (RES + 2 - poly[:, 1]) * k])
                    d.tint(u, c, wash_alpha)
                    if c in peeps.CLOTH_COLOURS and len(u) > 20:
                        d.hatch(u, side="left" if flip_light else "right", gap=2.2, alpha=0.5)
    # one compound shape: every contour of the mass, NaN-separated; ink.animate fills it with holes kept
    from skimage import measure
    S = type(d.strokes[0]) if d.strokes else None
    xs, ys = [], []
    for c in measure.find_contours(np.pad(mass, 1).astype(float), 0.5):
        if len(c) > 8:
            u = to_units(c[::2] - 1)
            xs += [*u[:, 0], np.nan]
            ys += [*u[:, 1], np.nan]
    if xs and S:
        d.strokes.append(S(np.array(xs), np.array(ys), 0, INK, "fill", 1.0))
    return d
