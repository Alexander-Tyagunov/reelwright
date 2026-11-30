"""The object library in the ink style (see ink.py). Each function returns a Drawing in local units, about 100 tall,
origin at the bottom centre. Order of strokes = order of drawing: outline first, details, marks, hatching last."""
import numpy as np

from ink import Drawing, W_DET, W_HATCH

RED, GREEN, BLUE = "#b4432e", "#3d7a4f", "#2f4f8a"


def phone(seed=1, button="refund", bubbles=2):
    """A smartphone with a chat: bubbles of text lines and a big button with pops."""
    d = Drawing(seed)
    body = d.rrect(-26, 0, 52, 100, 8)
    d.rrect(-22, 6, 44, 86, 4, main=False)
    d.rrect(-7, 92.5, 14, 3, 1.5, main=False)                 # notch
    d.hatch(body, side="right", gap=2.6)
    y = 80
    for i in range(bubbles):
        left = i % 2 == 0
        x0 = -18 if left else -8
        b = d.rrect(x0, y - 12, 26, 13, 4, main=False)
        d.path([x0 + (3 if left else 21), x0 + (0 if left else 25), x0 + (7 if left else 17)], [y - 12, y - 16, y - 12])
        d.text_lines(x0 + 4, y - 3.5, 18, 2, 4.2)
        y -= 22
    if button:
        btn = d.rrect(-15, 14, 30, 12, 4)
        d.hatch(btn, side="bottom", gap=2.2)
        d.pops(0, 20, 10, 5, 35, 145, 4)
    return d


def robot(seed=2, mood="happy"):
    d = Drawing(seed)
    head = d.rrect(-14, 62, 28, 22, 8)
    d.rrect(-10, 66, 20, 13, 5, main=False)
    for ex in (-4.5, 4.5):
        if mood == "happy":
            a = np.radians(np.linspace(20, 160, 10))
            d.path(ex + 2.2 * np.cos(a), 72 + 2.2 * np.sin(a) - 1, W_DET * 1.4)
        else:
            d.ellipse(ex, 72.5, 1.4, 1.8, lw=W_DET * 1.6)
    d.path([0, 0], [84, 91]); d.ellipse(0, 92.5, 2)
    body = d.rrect(-10, 30, 20, 30, 6)
    d.ellipse(0, 46, 3.5)
    d.hatch(body, side="right", gap=2.4)
    for sx in (-1, 1):
        d.curve([(sx * 10, 54), (sx * 17, 46), (sx * 15, 36)], W_DET * 1.3)
        d.path([sx * 5, sx * 5], [30, 8], W_DET * 1.4)
        d.ellipse(sx * 6, 6, 5, 2.5, lw=W_DET * 1.3)
    d.floor_shadow(0, 3, 16)
    return d


def person(seed=3, mood="angry", hair="messy", glasses=False, suit=False, hides_note=False):
    """A half-length cartoon customer: big head, emotion in brows and mouth, hair as short strokes."""
    d = Drawing(seed)
    # torso
    if suit:
        torso = d.curve([(-26, 0), (-24, 26), (-12, 38), (0, 40), (12, 38), (24, 26), (26, 0)], 2.4, kind="outline")
        d.path([-6, 0, 6], [38, 20, 38]); d.path([0, 0], [20, 0])
    else:
        d.curve([(-26, 0), (-24, 26), (-12, 38), (0, 40), (12, 38), (24, 26), (26, 0)], 2.4, kind="outline")
        d.curve([(-9, 38), (0, 33), (9, 38)])                       # sweater neckline
    tor = np.array([(-26, 0), (-24, 26), (-12, 38), (12, 38), (24, 26), (26, 0)])
    # head
    head = d.ellipse(0, 58, 17, 19, main=True)
    d.ellipse(-17.5, 57, 2.5, 4); d.ellipse(17.5, 57, 2.5, 4)    # ears
    # eyes
    for ex in (-6.5, 6.5):
        d.ellipse(ex, 58, 1.6, 2.2, lw=W_DET * 2.0)
    if glasses:
        for ex in (-6.5, 6.5):
            d.ellipse(ex, 58, 4.8, 4.2)
        d.path([-1.7, 1.7], [58.5, 58.5])
    brows = {"angry": ([(-10, 64.5), (-3, 62)], [(3, 62), (10, 64.5)]),
             "calm": ([(-10, 63.5), (-3, 64)], [(3, 64), (10, 63.5)]),
             "smug": ([(-10, 64), (-3, 65)], [(3, 64.5), (10, 66)])}[mood]
    for b in brows:
        p = np.array(b); d.path(p[:, 0], p[:, 1], W_DET * 1.8)
    mouth = {"angry": [(-4, 47.5), (0, 49.5), (4, 47.5)], "calm": [(-3.5, 49), (0, 47.8), (3.5, 49)],
             "smug": [(-5, 49.5), (0, 47), (5, 48.5), (7, 50)]}[mood]
    d.curve(mouth, W_DET * 1.4)
    # hair
    g = np.random.default_rng(seed)
    if hair == "messy":
        for k in range(22):
            a = np.radians(g.uniform(20, 160)); r0 = 17.5
            x0, y0 = r0 * np.cos(a), 58 + 19 * np.sin(a)
            d.path([x0, x0 + g.uniform(-5, 5)], [y0, y0 + g.uniform(3, 8)], W_DET * 1.2)
        d.hatch(np.column_stack([16 * np.cos(np.radians(np.linspace(15, 165, 20))),
                                 60 + 18 * np.sin(np.radians(np.linspace(15, 165, 20)))]), angle=70, gap=2.0)
    elif hair == "bun":
        d.ellipse(0, 80, 6, 5); d.curve([(-17, 60), (-12, 75), (0, 78), (12, 75), (17, 60)], W_DET * 1.3)
    else:  # neat
        d.curve([(-17, 62), (-10, 77), (4, 78), (16, 70), (17, 62)], W_DET * 1.4)
        d.hatch(np.array([(-17, 62), (-10, 77), (4, 78), (16, 70), (17, 62), (8, 70), (-8, 70)]), angle=60, gap=2.2)
    if mood == "angry":
        d.zigzag(-27, 72, 3, 3)
    d.hatch(tor, side="right", gap=3.0)
    if hides_note:
        d.poly([(24, 12), (36, 10), (37, 22), (25, 24)], main=False)
        d.text_lines(27, 19, 7, 2, 3)
        d.pops(37, 22, 4, 3, 10, 70, 3)
    return d


def note(seed=4, lines=4, stamp=None):
    """A sheet of paper with text lines; optional stamp ('blocked' red, 'allowed' green)."""
    d = Drawing(seed)
    sheet = d.poly([(-20, 0), (20, 0), (20, 46), (-14, 46), (-20, 40)])
    d.path([-20, -14, -14], [40, 40, 46])                          # folded corner
    d.text_lines(-15, 36, 30, lines, 6.5)
    d.hatch(sheet, side="right", gap=3.2, alpha=0.5)
    if stamp:
        col = RED if stamp == "blocked" else GREEN
        d.rrect(-14, 8, 28, 11, 2, main=False, lw=2.2, color=col)
    return d


def door(seed=5, open_=True):
    d = Drawing(seed)
    d.poly([(0, 0), (0, 100), (40, 100), (40, 0)], closed=False)
    d.poly([(-4, 0), (-4, 104), (44, 104), (44, 0)], closed=False)
    if open_:
        leaf = d.poly([(40, 0), (40, 100), (58, 94), (58, 6)])
        d.ellipse(54, 48, 1.6)
        d.hatch(np.array([(0, 0), (0, 100), (40, 100), (40, 0)]), angle=50, gap=2.6, cross=True, alpha=0.7)
        d.hatch(leaf, side="right", gap=3.0)
    d.floor_shadow(20, 1, 30)
    return d
