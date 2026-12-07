"""Pen-and-ink doodles drawn in code: a stroke engine and a library of objects in one house style.

Style (derived from four reference drawings, SupportGuard 2026-11-29):
- main contours in two passes: a bold line (W_OUT) and a thinner second pass a hair off it, with its own wobble;
- inner details thin (W_DET); hatching thinner still (W_HATCH), short parallel strokes at 45 degrees on the shadow
  side (right and below), cross-hatched where darker;
- devices are rounded rectangles, nested for a bezel; text is drawn as wavy lines, never letters (key words are
  lettered separately with the film's font);
- emphasis by marks: radiating ticks ("pop"), a zigzag (anger), a hatched contact shadow under anything on the floor;
- faces: big head, dot eyes with a highlight, brows and mouth carry the emotion, hair as clusters of short strokes.

A Drawing is an ordered list of strokes in its own units (about 100 = the object's height); place() maps it onto the
page. animate() reveals strokes in order along their length; the pencil tip sits at the head of the line.
"""
import matplotlib.colors
import numpy as np
from matplotlib.path import Path

INK = "#2f2a26"
W_OUT, W_OUT2, W_DET, W_HATCH = 2.6, 1.3, 1.5, 0.9


class Stroke:
    __slots__ = ("x", "y", "lw", "color", "kind", "alpha")

    def __init__(self, x, y, lw=W_DET, color=INK, kind="detail", alpha=1.0):
        self.x, self.y = np.asarray(x, float), np.asarray(y, float)
        self.lw, self.color, self.kind, self.alpha = lw, color, kind, alpha

    def length(self):
        return float(np.nansum(np.hypot(np.diff(self.x), np.diff(self.y)))) if len(self.x) > 1 else 0.0


def _wobble(x, y, amp, seed, freq=2.0):
    """Low-frequency hand wobble along a polyline, plus a tiny overshoot of the end."""
    g = np.random.default_rng(seed)
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(x)
    if n < 2:
        return x, y
    seg = np.hypot(np.diff(x), np.diff(y))
    s = np.concatenate([[0], np.cumsum(seg)])
    L = s[-1] if s[-1] > 0 else 1.0
    u = s / L
    ph = g.uniform(0, 2 * np.pi, 2)
    off = amp * (np.sin(2 * np.pi * freq * u + ph[0]) * 0.6 + np.sin(2 * np.pi * freq * 2.3 * u + ph[1]) * 0.4)
    tx = np.gradient(x)
    ty = np.gradient(y)
    tl = np.hypot(tx, ty) + 1e-9
    nx, ny = -ty / tl, tx / tl
    return x + off * nx, y + off * ny


def _resample(x, y, step=1.5):
    x, y = np.asarray(x, float), np.asarray(y, float)
    seg = np.hypot(np.diff(x), np.diff(y))
    s = np.concatenate([[0], np.cumsum(seg)])
    if s[-1] == 0:
        return x, y
    n = max(2, int(s[-1] / step))
    u = np.linspace(0, s[-1], n)
    return np.interp(u, s, x), np.interp(u, s, y)


class Drawing:
    """An ordered set of strokes in local units. Build with the shape helpers, then place() on the page."""

    def __init__(self, seed=0):
        self.strokes, self.seed = [], seed
        self._k = 0

    def _s(self):
        self._k += 1
        return self.seed * 1000 + self._k

    # ---- low level
    def path(self, x, y, lw=W_DET, color=INK, kind="detail", wob=0.5, alpha=1.0):
        x, y = _resample(x, y, 1.2)
        x, y = _wobble(x, y, wob, self._s())
        self.strokes.append(Stroke(x, y, lw, color, kind, alpha))
        return self

    def outline(self, x, y, color=INK, wob=0.6, lw=W_OUT):
        """A main contour: a bold pass, then a thinner second pass a hair off (the pen goes round twice)."""
        x, y = _resample(x, y, 1.2)
        x1, y1 = _wobble(x, y, wob, self._s())
        self.strokes.append(Stroke(x1, y1, lw, color, "outline"))
        x2, y2 = _wobble(x + 0.5, y - 0.4, wob * 1.3, self._s())
        self.strokes.append(Stroke(x2, y2, W_OUT2 * lw / W_OUT, color, "outline2", 0.55))
        return self

    # ---- shapes (return the polygon for hatching)
    def rrect(self, x, y, w, h, r, main=True, lw=None, color=INK):
        r = min(r, w / 2, h / 2)
        pts = []
        for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
            a = np.radians(np.linspace(a0, a0 + 90, 8))
            pts += list(zip(cx + r * np.cos(a), cy + r * np.sin(a)))
        pts.append(pts[0])
        px, py = np.array(pts).T
        if main:
            self.outline(px, py, color, lw=lw or W_OUT)
        else:
            self.path(px, py, lw or W_DET, color, "detail")
        return np.array(pts)

    def ellipse(self, cx, cy, rx, ry=None, main=False, lw=None, color=INK, a0=0, a1=360, kind=None):
        ry = rx if ry is None else ry
        a = np.radians(np.linspace(a0, a1 + (12 if a1 - a0 >= 360 else 0), 48))
        px, py = cx + rx * np.cos(a), cy + ry * np.sin(a)
        if main:
            self.outline(px, py, color, lw=lw or W_OUT)
        else:
            self.path(px, py, lw or W_DET, color, kind or "detail")
        return np.column_stack([px, py])

    def poly(self, pts, main=True, closed=True, lw=None, color=INK):
        p = np.array(pts, float)
        if closed:
            p = np.vstack([p, p[:1]])
        if main:
            self.outline(p[:, 0], p[:, 1], color, lw=lw or W_OUT)
        else:
            self.path(p[:, 0], p[:, 1], lw or W_DET, color, "detail")
        return p

    def curve(self, pts, lw=W_DET, color=INK, kind="detail", n=40):
        """A smooth quadratic/cubic-ish curve through control points (Catmull-Rom)."""
        p = np.array(pts, float)
        if len(p) < 3:
            return self.path(p[:, 0], p[:, 1], lw, color, kind)
        P = np.vstack([p[:1], p, p[-1:]])
        out = []
        for i in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            t = np.linspace(0, 1, max(4, n // (len(p) - 1)))[:, None]
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 +
                              (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        c = np.vstack(out)
        return self.path(c[:, 0], c[:, 1], lw, color, kind)

    # ---- marks
    def hatch(self, poly, angle=45, gap=4.0, lw=W_HATCH, color=INK, side=None, cross=False, alpha=0.8):
        """Short parallel strokes clipped to a polygon; side='right'/'bottom'/... keeps only that part."""
        poly = np.asarray(poly, float)
        path = Path(poly)
        xmin, ymin = poly.min(0)
        xmax, ymax = poly.max(0)
        if side:
            w, h = xmax - xmin, ymax - ymin
            cut = {"right": (xmin + 0.62 * w, xmax, ymin, ymax), "left": (xmin, xmin + 0.38 * w, ymin, ymax),
                   "bottom": (xmin, xmax, ymin, ymin + 0.35 * h), "top": (xmin, xmax, ymin + 0.65 * h, ymax)}[side]
        else:
            cut = (xmin, xmax, ymin, ymax)
        ang = np.radians(angle)
        d = np.array([np.cos(ang), np.sin(ang)])
        nrm = np.array([-d[1], d[0]])
        diag = np.hypot(xmax - xmin, ymax - ymin)
        c = np.array([(xmin + xmax) / 2, (ymin + ymax) / 2])
        g = np.random.default_rng(self._s())
        for k in np.arange(-diag / 2, diag / 2, gap):
            base = c + nrm * (k + g.uniform(-0.6, 0.6))
            t = np.linspace(-diag / 2, diag / 2, int(diag) + 2)
            pts = base[None, :] + t[:, None] * d[None, :]
            inside = path.contains_points(pts) & (pts[:, 0] >= cut[0]) & (pts[:, 0] <= cut[1]) & \
                (pts[:, 1] >= cut[2]) & (pts[:, 1] <= cut[3])
            # contiguous runs, shortened a little at both ends (hatching stops short of the line)
            idx = np.flatnonzero(np.diff(np.concatenate([[0], inside.astype(int), [0]])))
            for a, b in zip(idx[::2], idx[1::2]):
                if b - a < 4:
                    continue
                a2, b2 = a + 1, b - 2
                seg = pts[a2:b2]
                self.strokes.append(Stroke(seg[:, 0], seg[:, 1], lw, color, "hatch", alpha))
        if cross:
            self.hatch(poly, angle - 90, gap * 1.4, lw, color, side, False, alpha * 0.8)
        return self

    def text_lines(self, x, y, w, n=3, gap=7, lw=W_DET, color=INK, last=0.6):
        """Lines standing for text: slightly wavy, the last one shorter."""
        for i in range(n):
            ww = w * (last if i == n - 1 else np.random.default_rng(self._s()).uniform(0.82, 1.0))
            xs = np.linspace(x, x + ww, 20)
            self.path(xs, np.full_like(xs, y - i * gap), lw, color, "detail", wob=0.6)
        return self

    def pops(self, cx, cy, r, n=5, a0=30, a1=150, length=5, lw=W_DET, color=INK):
        """Radiating ticks around something that just happened."""
        for a in np.radians(np.linspace(a0, a1, n)):
            self.path([cx + r * np.cos(a), cx + (r + length) * np.cos(a)],
                      [cy + r * np.sin(a), cy + (r + length) * np.sin(a)], lw, color, "mark", wob=0.2)
        return self

    def zigzag(self, x, y, s=6, n=3, lw=W_DET, color=INK):
        xs = [x + (i % 2) * s for i in range(2 * n + 1)]
        ys = [y - i * s * 0.55 for i in range(2 * n + 1)]
        return self.path(xs, ys, lw, color, "mark", wob=0.2)

    def dot(self, cx, cy, rx, ry=None, color="#2f2a26", highlight=True):
        """A solid ink dot (pupil), with a paper-coloured highlight at upper right."""
        ry = rx if ry is None else ry
        a = np.linspace(0, 2 * np.pi, 24)
        self.strokes.append(Stroke(cx + rx * np.cos(a), cy + ry * np.sin(a), 0, color, "fill"))
        if highlight:
            self.strokes.append(Stroke(cx + rx * 0.35 + rx * 0.3 * np.cos(a), cy + ry * 0.35 + ry * 0.28 * np.sin(a), 0,
                                       "#fbf6ea", "fill"))
        return self

    def tint(self, poly, color, alpha=0.32):
        """A translucent marker wash over a shape (a sketchnote highlight). Put it after the outline."""
        p = np.asarray(poly, float)
        self.strokes.append(Stroke(p[:, 0], p[:, 1], 0, color, "fill", alpha))
        return self

    def occlude(self, poly, tint=None, tint_alpha=0.32, paper="#f1e8d5"):
        """Opaque fill so a shape in front hides the lines behind it (stacks, piles, overlaps). Call it before the
        shape's outline. With tint, the fill is the paper already washed with that colour (washes sit under all
        line work, so a separate wash would be hidden by this fill)."""
        p = np.asarray(poly, float)
        c = np.array(matplotlib.colors.to_rgb(paper))
        if tint is not None:
            c = (1 - tint_alpha) * c + tint_alpha * np.array(matplotlib.colors.to_rgb(tint))
        self.strokes.append(Stroke(p[:, 0], p[:, 1], 0, matplotlib.colors.to_hex(c), "fill", 1.0))
        return self

    def floor_shadow(self, cx, cy, rx, ry=3.0):
        el = self.ellipse(cx, cy, rx, ry, False, W_HATCH, kind="hatch")
        self.strokes.pop()  # keep only the hatching, not the ellipse line
        return self.hatch(el, angle=20, gap=2.6, alpha=0.6)

    # ---- placement
    def place(self, x, y, scale=1.0, flip=False):
        """Return strokes mapped to the page: local (0,0) -> (x,y), 1 unit -> scale px."""
        out = []
        for s in self.strokes:
            sx = -s.x if flip else s.x
            out.append(Stroke(x + sx * scale, y + s.y * scale, s.lw * max(0.75, min(1.6, scale / 4.0)), s.color,
                              s.kind, s.alpha))
        return out


# ---------------------------------------------------------------- animation
ORDER = {"outline": 0, "outline2": 0, "detail": 1, "mark": 2, "hatch": 3, "fill": 1}


def animate(ax, strokes, start, dur, t, end=None, fade=0.4, pencil=None):
    """Draw `strokes` revealed over [start, start+dur] at time t: in their given order, by length, with hatching
    sped up (it is quick strokes). Returns the head position (for the pencil) or None when finished."""
    if t < start:
        return None
    a = 1.0 if end is None else float(np.clip((end - t) / fade, 0, 1))
    if a <= 0:
        return None
    # the pen's second pass round each contour comes after the details, so the parts that name the object
    # appear right after the silhouette (icon lab finding: with both passes first, 40 % of the ink was bare boxes)
    # An opaque fill (occlusion) starts a new layer: the reordering stays inside each layer, or a back
    # shape's second pass would be drawn over the shape in front of it.
    layers, cur = [], []
    for s in strokes:
        if s.kind == "fill" and s.alpha >= 0.9 and cur:
            layers.append(cur)
            cur = []
        cur.append(s)
    layers.append(cur)
    strokes = [s for lay in layers for s in
               [s for s in lay if s.kind not in ("outline2", "hatch")] + [s for s in lay if s.kind == "outline2"] +
               [s for s in lay if s.kind == "hatch"]]
    w = np.array([s.length() * (0.35 if s.kind == "hatch" else 0.15 if s.kind == "fill" else 1.0) for s in strokes])
    total = w.sum() or 1.0
    done = t >= start + dur
    budget = total * 1.000001 + 1.0 if done else total * np.clip((t - start) / max(dur, 1e-6), 0, 1)
    head = None
    for s, ws in zip(strokes, w):
        if budget <= 0:
            break
        if s.kind == "fill":
            if budget >= ws:
                # washes (translucent) sit under all line work; solid fills (occlusion, pupils) keep drawing
                # order, so a shape in front hides lines behind it (matplotlib otherwise draws every fill first)
                z = 1.9 if s.alpha < 0.9 else 2
                if np.isnan(s.x).any():          # compound shape (NaN-separated rings): holes stay open
                    from matplotlib.patches import PathPatch
                    from matplotlib.path import Path as _P
                    verts, codes = [], []
                    for ring in np.split(np.column_stack([s.x, s.y]), np.flatnonzero(np.isnan(s.x)) + 1):
                        ring = ring[~np.isnan(ring[:, 0])]
                        if len(ring) > 2:
                            verts += [*ring, ring[0]]
                            codes += [_P.MOVETO] + [_P.LINETO] * (len(ring) - 1) + [_P.CLOSEPOLY]
                    if verts:
                        ax.add_patch(PathPatch(_P(np.array(verts), codes), facecolor=s.color, edgecolor="none",
                                               alpha=a * s.alpha, zorder=z))
                else:
                    ax.fill(s.x, s.y, color=s.color, alpha=a * s.alpha, lw=0, zorder=z)
            budget -= ws
            continue
        if budget >= ws:
            ax.plot(s.x, s.y, color=s.color, lw=s.lw, alpha=a * s.alpha, solid_capstyle="round",
                    solid_joinstyle="round")
            budget -= ws
        else:
            n = max(2, int(len(s.x) * budget / max(ws, 1e-6)))
            ax.plot(s.x[:n], s.y[:n], color=s.color, lw=s.lw, alpha=a * s.alpha, solid_capstyle="round")
            head = (s.x[n - 1], s.y[n - 1])
            budget = 0
    return head


def draw_pencil(ax, head, size=60, alpha=1.0):
    """The Short's yellow pencil, tip at `head`, leaning up and right."""
    if head is None:
        return
    import matplotlib.patches as P
    x, y = head
    ang = np.radians(35)
    d = np.array([np.cos(ang), np.sin(ang)])
    n = np.array([-d[1], d[0]])
    tip = np.array([x, y])
    cone = tip + d * size * 0.28
    body = cone + d * size * 1.6
    w = size * 0.09
    ax.add_patch(P.Polygon([tip, cone + n * w, cone - n * w], color="#d9b48a", alpha=alpha, zorder=20, lw=0))
    ax.add_patch(P.Polygon([tip, tip + d * size * 0.09 + n * w * 0.32, tip + d * size * 0.09 - n * w * 0.32],
                           color="#3a3530", alpha=alpha, zorder=21, lw=0))
    ax.add_patch(P.Polygon([cone + n * w, body + n * w, body - n * w, cone - n * w], color="#e9b92f", alpha=alpha,
                           zorder=20, lw=0))
    ax.add_patch(P.Polygon([cone + n * w * 0.25, body + n * w * 0.25, body - n * w * 0.25, cone - n * w * 0.25],
                           color="#f4cf55", alpha=alpha * 0.8, zorder=20, lw=0))
