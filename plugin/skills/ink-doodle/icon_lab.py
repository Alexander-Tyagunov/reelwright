"""Icon lab: the loop that teaches the icon library what reads and what does not.

  python3 icon_lab.py sheets OUTDIR      blind sheets: every icon at its size in the film, at its minimum size,
                                         and with only the first 40 % of its ink drawn; numbered in shuffled
                                         order with no names, plus a key file to check guesses afterwards.
  python3 icon_lab.py verdict NAME pass|fail WHO "what the viewer saw / what to fix"
                                         records a verdict for the icon's current drawing in icons_ledger.json.
  python3 icon_lab.py status             lists icons whose current drawing has no pass from a human viewer.

A pass comes from a person who did not draw the icon (the owner, a viewer), never from the agent that drew it:
the agent's own checks are recorded as "fail" notes or as the automatic rules below, not as passes. A verdict is
tied to a hash of the icon's strokes, so changing a drawing makes it unreviewed again. Failures stay in the
ledger with their reason; they are what the rules in the ink-doodle skill are distilled from.
"""
import hashlib
import json
import os
import random
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

try:
    import reel_doodle as dl  # noqa: E402  (plugin)
except ImportError:
    import dl  # noqa: E402
import ink  # noqa: E402
from icons import ICONS  # noqa: E402

LEDGER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons_ledger.json")
W, H = 1920, 1080


def drawing_hash(d):
    h = hashlib.sha1()
    for s in d.strokes:
        h.update(s.kind.encode())
        h.update(np.round(np.concatenate([s.x, s.y]), 1).tobytes())
        h.update(s.color.encode())
    return h.hexdigest()[:12]


def bbox(d):
    xs = np.concatenate([s.x for s in d.strokes])
    ys = np.concatenate([s.y for s in d.strokes])
    return xs.min(), xs.max(), ys.min(), ys.max()


def ink_coverage(d, px):
    """Share of the icon's bounding box covered by dark line ink (washes do not count) when shown `px` tall.
    Icons that read in the lab sit at 0.11-0.35 at their min_px; outside 0.08-0.40 they are ghosts or blobs."""
    x0, x1, y0, y1 = bbox(d)
    sc = px / max(y1 - y0, 1e-6)
    wpx, hpx = int((x1 - x0) * sc) + 8, int(px) + 8
    fig = plt.figure(figsize=(wpx / 100, hpx / 100), dpi=100)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(-4, wpx - 4); ax.set_ylim(-4, hpx - 4); ax.axis("off")
    strokes = d.place(-x0 * sc, -y0 * sc, sc)
    ink.animate(ax, strokes, 0, 1, 2)
    fig.canvas.draw()
    a = np.asarray(fig.canvas.buffer_rgba())[..., :3].mean(-1)
    plt.close(fig)
    return float((a < 130).mean())


def _sheet(items, out, px, frac=1.0, title=""):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    ax.imshow(dl.BACKGROUND, extent=(0, W, 0, H), zorder=-1)
    cols = 7
    cw, ch = W / cols, (H - 60) / ((len(items) + cols - 1) // cols)
    for i, (num, name) in enumerate(items):
        d = ICONS[name]["fn"]()
        x0, x1, y0, y1 = bbox(d)
        p = px if px else ICONS[name]["min_px"]
        sc = min(p / (y1 - y0), (cw - 30) / (x1 - x0))
        cx = (i % cols + 0.5) * cw
        cy = H - 60 - (i // cols + 1) * ch + 30
        st = d.place(cx - (x0 + x1) / 2 * sc, cy - y0 * sc, sc)
        ink.animate(ax, st, 0, 1, frac if frac < 1 else 2)
        ax.text(cx - cw / 2 + 12, cy + ch - 50, str(num), fontsize=14, color="#8a8178")
    ax.text(20, H - 40, title, fontsize=16, color="#8a8178")
    fig.savefig(out)
    plt.close(fig)


def sheets(outdir, seed=None):
    os.makedirs(outdir, exist_ok=True)
    names = list(ICONS)
    random.Random(seed if seed is not None else int(time.time())).shuffle(names)
    items = list(enumerate(names, 1))
    _sheet(items, f"{outdir}/blind_film.png", 150, title="what is each? (as shown in the film, 150 px)")
    _sheet(items, f"{outdir}/blind_min.png", None, title="smallest allowed size")
    _sheet(items, f"{outdir}/blind_early.png", 150, 0.4, title="first 40 % of the ink")
    with open(f"{outdir}/key.json", "w") as f:
        json.dump({n: name for n, name in items}, f, indent=1)
    return items


def load():
    return json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}


def verdict(name, v, note, by):
    led = load()
    d = ICONS[name]["fn"]()
    led.setdefault(name, []).append(dict(hash=drawing_hash(d), verdict=v, by=by, note=note,
                                         coverage=round(ink_coverage(d, ICONS[name]["min_px"]), 3),
                                         date=time.strftime("%Y-%m-%d")))
    json.dump(led, open(LEDGER, "w"), indent=1, ensure_ascii=False)


def unreviewed():
    led = load()
    out = []
    for name, meta in ICONS.items():
        h = drawing_hash(meta["fn"]())
        ok = any(e["hash"] == h and e["verdict"] == "pass" and not e.get("by", "").startswith("claude")
                 for e in led.get(name, []))
        if not ok:
            out.append(name)
    return out


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "sheets":
        for n, name in sheets(sys.argv[2]):
            print(n, name)
    elif cmd == "verdict":
        verdict(sys.argv[2], sys.argv[3], sys.argv[5], sys.argv[4])
    elif cmd == "status":
        for name in unreviewed():
            d = ICONS[name]["fn"]()
            print(name, round(ink_coverage(d, ICONS[name]["min_px"]), 3))
