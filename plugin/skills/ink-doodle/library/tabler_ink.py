"""5,500 everyday objects and symbols, redrawn in the ink house style from Tabler Icons (MIT).

Tabler draws every icon as 2 px strokes on a 24 grid, from a canonical view, with tags and a category for each
one (5,525 outline icons, 3.54). Here each stroke is resampled and redrawn by the ink engine: wobble, the longest
contour gets the pen's two passes, closed shapes can take a hatch or a colour wash. That gives the library the
breadth of a professional icon set and the look of one hand.

    python3 -I tabler_ink.py build TABLER_PACKAGE_DIR OUT.json     # one-off (needs pip svgpath2mpl)
    from tabler_ink import icon                                     # icon("coffee") -> ink.Drawing, 100 units tall
"""
import functools
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ink import Drawing, W_DET  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def build(pkg, out):
    meta = json.load(open(os.path.join(pkg, "icons.json")))
    nodes = json.load(open(os.path.join(pkg, "tabler-nodes-outline.json")))
    from svgpath2mpl import parse_path                      # build only
    lib = {}
    for name, els in nodes.items():
        m = meta.get(name, {})
        ds = [a["d"] for tag, a in els if tag == "path" and not a["d"].startswith("M0 0h24v24H0z")]
        pls = [np.round(np.asarray(poly), 2).flatten().tolist() for dd in ds
               for poly in parse_path(dd).to_polygons(closed_only=False) if len(poly) >= 2]
        if pls:
            lib[name] = {"c": m.get("category", ""), "t": [str(t) for t in m.get("tags", [])], "p": pls}
    json.dump({"source": "Tabler Icons 3.54.0 outline (MIT, https://tabler.io/icons)", "icons": lib},
              open(out, "w"), separators=(",", ":"))
    print(len(lib))


@functools.lru_cache(maxsize=1)
def lib():
    return json.load(open(os.path.join(HERE, "tabler.json")))["icons"]


def polylines(name):
    """The icon's strokes as polylines in 100-unit space, y up, origin bottom centre (x -50..50)."""
    out = []
    for flat in lib()[name]["p"]:
        xy = np.asarray(flat, float).reshape(-1, 2)
        out.append(np.column_stack([(xy[:, 0] - 12) * 100 / 24, (24 - xy[:, 1]) * 100 / 24]))
    return out


def _closed(pl):
    return np.hypot(*(pl[0] - pl[-1])) < 0.5 and len(pl) > 3


def icon(name, seed=None, wash=None, hatch=False, color=None):
    """Redraw Tabler icon `name` in ink. wash: colour for a marker wash inside the largest closed shape;
    hatch: hatch the right part of that shape. Strokes are ordered longest first (silhouette, then details)."""
    from ink import INK
    pls = polylines(name)
    pls.sort(key=lambda p: -np.sum(np.hypot(*np.diff(p, axis=0).T)))
    d = Drawing(seed if seed is not None else (abs(hash(name)) % 997))
    col = color or INK
    biggest = None
    for i, pl in enumerate(pls):
        if i == 0:
            d.outline(pl[:, 0], pl[:, 1], col, wob=0.5, lw=2.4)
        else:
            d.path(pl[:, 0], pl[:, 1], 2.0, col, "detail", wob=0.4)
        if biggest is None and _closed(pl):
            biggest = pl
    if biggest is not None and wash:
        d.tint(biggest, wash, 0.35)
    if biggest is not None and hatch:
        d.hatch(biggest, side="right", gap=3.2, alpha=0.6)
    return d


def search(query, k=10, category=None):
    """Rank icons for a free-text query: exact name, name words, tags, category. Returns [(name, score)]."""
    q = [w for w in query.lower().replace("-", " ").split() if w]
    res = []
    for name, m in lib().items():
        if category and m["c"].lower() != category.lower():
            continue
        words = name.split("-")
        tags = " ".join(m["t"]).lower()
        s = 0.0
        if name == "-".join(q):
            s += 10
        for w in q:
            if w in words:
                s += 4 if words[0] == w else 3
            elif any(t == w for t in m["t"]):
                s += 2
            elif w in tags:
                s += 0.7
            if w == m["c"].lower():
                s += 1
        if s > 0:
            s -= 0.15 * (len(words) - 1) + (1.5 if "off" in words else 0)   # plain icons before variants
            res.append((name, round(s, 2)))
    return sorted(res, key=lambda r: -r[1])[:k]


if __name__ == "__main__":
    if sys.argv[1] == "build":
        build(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "search":
        print(search(" ".join(sys.argv[2:])))
