"""Small-object vocabulary in the ink style: every icon is built for recognition, not realism.

Rules each icon follows (see the ink-doodle skill, "Recognizable icons"):
  1. Canonical view: the view people picture when they hear the word (Palmer, Rosch & Chase 1981), usually
     a three-quarter view from slightly above that shows the most surfaces; flat things straight on.
  2. Diagnostic parts: at least two parts people need to name the object (book = spine + page edges,
     laptop = hinged screen + keyboard). These are listed in ICONS[name]["parts"].
  3. Most telling strokes first: silhouette, then the diagnostic parts, then texture, so the object reads
     while it is still being drawn (Pixelor, Bhunia et al. 2020).
  4. One colour job: a marker wash only where colour carries identity (sticky note yellow, attack red).
  5. Size: drawn about 100 units tall; never shown under ICONS[name]["min_px"] on a 1080p frame.

Each function returns a Drawing in local units, origin at the bottom centre, like ink_objects.
"""
import numpy as np

from ink import Drawing, W_DET

RED, GREEN, BLUE, YELLOW, INKC = "#b4432e", "#3d7a4f", "#2f4f8a", "#e8b923", "#2f2a26"


def book(seed=40, sealed=False):
    """Closed hardback, 3/4 view from slightly above: front cover, page block showing on top and right side
    (the page lines are what say 'book'), rounded spine on the left, a red ribbon."""
    d = Drawing(seed)
    cover = np.array([(-30, 0), (22, 0), (22, 80), (-30, 80), (-30, 0)])
    d.poly(cover[:-1])
    top = np.array([(-30, 80), (22, 80), (36, 94), (-16, 94)])
    side = np.array([(22, 0), (36, 14), (36, 94), (22, 80)])
    d.poly(top, main=False); d.poly(side, main=False)
    for k in range(1, 5):                                                            # page lines, top and side
        f = k / 5
        d.path([-30 + 14 * f + 2, 22 + 14 * f - 1], [80 + 14 * f, 80 + 14 * f], 0.8)
        d.path([22 + 14 * f, 22 + 14 * f], [14 * f + 2, 80 + 14 * f - 2], 0.8)
    d.path([-30, -36, -36, -30], [2, 8, 76, 80], 2.6, kind="outline")                 # rounded spine
    d.path([-12, -10, -8, -10, -6], [87, 70, 64, 68, 62], 1.8, RED, "mark")           # ribbon
    d.rrect(-20, 48, 32, 16, 3, main=False)                                         # title label
    d.path([-15, 7], [56, 56], 0.9)
    d.tint(cover, BLUE, 0.3)
    d.hatch(np.array([(-30, 2), (-36, 8), (-36, 76), (-30, 80), (-30, 2)]), angle=80, gap=2.2)
    if sealed:
        d.path([-36, 22, 36], [30, 30, 44], 3.0, RED, "mark")                          # strap
        d.ellipse(-4, 34, 6, 7, a0=0, a1=180, lw=2.0)                                  # padlock
        body = np.array([(-13, 14), (5, 14), (5, 34), (-13, 34), (-13, 14)])
        d.occlude(body, YELLOW, 0.6); d.poly(body[:-1], lw=2.2)
        d.dot(-4, 24, 2.2, highlight=False)
        d.tint(body, YELLOW, 0.6)
    return d


def open_book(seed=41):
    """Open book seen from above the reader: two curved pages from a centre gutter, lines of text."""
    d = Drawing(seed)
    left = np.array([(0, 8), (-14, 14), (-44, 12), (-46, 80), (-16, 84), (0, 76)])
    right = left * [-1, 1]
    d.curve([(0, 76), (-16, 84), (-46, 80)], 2.6, kind="outline")
    d.curve([(0, 76), (16, 84), (46, 80)], 2.6, kind="outline")
    d.path([-46, -44], [80, 12], 2.6, kind="outline")
    d.path([46, 44], [80, 12], 2.6, kind="outline")
    d.curve([(0, 8), (-14, 14), (-44, 12)], 2.6, kind="outline")
    d.curve([(0, 8), (14, 14), (44, 12)], 2.6, kind="outline")
    d.path([0, 0], [8, 76], W_DET)                                                    # gutter
    d.curve([(-46, 12), (-20, 6), (0, 4), (20, 6), (46, 12)], 1.6)                   # cover edge below
    for side in (-1, 1):
        for i in range(6):
            y = 68 - i * 9
            xs = np.array([6, 38 if i < 5 else 24]) * side
            d.path(xs, [y + 2, y], 0.9)
    d.hatch(np.vstack([left, left[:1]]), angle=80, gap=3.5, side="right", alpha=0.5)
    return d


def sticky_note(seed=42, color=YELLOW, lines=3, tilt=-4):
    """A square note, straight on, with a curled bottom-right corner and a wash of colour."""
    d = Drawing(seed)
    a = np.radians(tilt)
    R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    pts = np.array([(-36, 4), (24, 4), (36, 16), (36, 76), (-36, 76)]) @ R.T
    p = d.poly(pts)
    curl = np.array([(24, 4), (26, 15), (36, 16)]) @ R.T
    d.poly(curl, main=False, closed=True)
    d.tint(p, color, 0.55)
    d.hatch(np.vstack([curl, curl[:1]]), angle=30, gap=2.0)
    for i in range(lines):
        w = 56 if i < lines - 1 else 34
        q = np.array([(-28, 62 - i * 13), (-28 + w, 62 - i * 13)]) @ R.T
        d.path(q[:, 0], q[:, 1], 1.4)
    return d


def note_stack(seed=43, n=3, color=YELLOW):
    """Several sticky notes fanned, so 'notes' reads as plural; each one hides the ones behind it."""
    d = Drawing(seed)
    for i, (dx, dy, tilt) in enumerate([(-16, 14, -12), (14, 10, 8), (0, 0, -2)][:n]):
        s = sticky_note(seed + i, color, 3 if i == n - 1 else 0, tilt)
        for st in s.strokes:
            st.x = st.x * 0.85 + dx
            st.y = st.y * 0.85 + dy
        outline = next(st for st in s.strokes if st.kind == "outline")
        d.occlude(np.column_stack([outline.x, outline.y]), color, 0.55)
        d.strokes += s.strokes
    return d


def exam_paper(seed=44, grade="A+"):
    """A test sheet straight on: name line, numbered questions with ticks and a cross, a circled red grade."""
    d = Drawing(seed)
    d.poly([(-32, 0), (32, 0), (32, 100), (-32, 100)])
    d.path([-26, 6], [90, 90], W_DET)                                                 # name line
    for i in range(4):
        y = 74 - i * 17
        d.rrect(-26, y - 4, 8, 8, 1.5, main=False)
        d.path([-14, 18 - 8 * (i % 2)], [y, y], 0.9)
        if i == 2:
            d.path([-26, -18], [y + 4, y - 4], 1.8, RED, "mark"); d.path([-26, -18], [y - 4, y + 4], 1.8, RED, "mark")
        else:
            d.path([-26, -23, -17], [y, y - 4, y + 5], 1.8, GREEN, "mark")
    d.ellipse(20, 86, 12, 9, lw=1.8, color=RED, kind="mark")
    d.path([14, 18, 22, 16, 21], [80, 92, 80, 85, 85], 1.8, RED, "mark")             # A
    d.path([24, 30], [86, 86], 1.6, RED, "mark"); d.path([27, 27], [83, 89], 1.6, RED, "mark")
    d.path([-36, -32, -28], [96, 100, 96], 1.8)                                       # staple
    return d


def gauge(seed=45, needle=0.25, zones=True):
    """A meter straight on: half-dial with ticks, green-to-red zones, needle on a pivot, a stand."""
    d = Drawing(seed)
    d.ellipse(0, 30, 46, 46, main=True, a0=0, a1=180)
    d.path([-46, 46], [30, 30], 2.6, kind="outline")
    for k in range(9):
        a = np.radians(180 - k * 22.5)
        r0 = 34 if k % 2 else 30
        d.path([r0 * np.cos(a), 40 * np.cos(a)], [30 + r0 * np.sin(a), 30 + 40 * np.sin(a)], 1.2)
    if zones:
        a = np.radians(np.linspace(180, 95, 20)); g = np.radians(np.linspace(85, 0, 20))
        d.path(43 * np.cos(a), 30 + 43 * np.sin(a), 3.2, GREEN, "mark", alpha=0.8)
        d.path(43 * np.cos(g), 30 + 43 * np.sin(g), 3.2, RED, "mark", alpha=0.8)
    an = np.radians(180 - 180 * needle)
    d.path([0, 34 * np.cos(an)], [30, 30 + 34 * np.sin(an)], 2.4, INKC, "mark")
    d.dot(0, 30, 3.5, highlight=False)
    d.poly([(-14, 30), (14, 30), (20, 18), (-20, 18)], main=False)                    # stand
    d.hatch([(-14, 30), (14, 30), (20, 18), (-20, 18), (-14, 30)], gap=2.4)
    return d


def laptop(seed=46, screen="lines"):
    """An open laptop, three-quarter view from the front: tilted screen with bezel, keyboard deck, trackpad."""
    d = Drawing(seed)
    scr = d.poly([(-36, 40), (36, 40), (40, 100), (-40, 100)])
    d.poly([(-32, 45), (32, 45), (35, 95), (-35, 95)], main=False)
    deck = d.poly([(-36, 40), (36, 40), (50, 6), (-50, 6)])
    d.path([-50, 50], [3, 3], 2.2)                                                    # deck thickness
    for r in range(3):                                                                # key rows
        y = 34 - r * 7
        x0, x1 = -33 - r * 3, 33 + r * 3
        xs = np.linspace(x0, x1, 10 + r)
        for xa, xb in zip(xs[:-1], xs[1:]):
            d.path([xa + 0.8, xb - 0.8], [y, y], 1.0)
    d.rrect(-10, 9, 20, 7, 1.5, main=False)                                         # trackpad
    if screen == "lines":
        d.text_lines(-26, 86, 40, 4, 9, 1.1)
    d.tint(scr, BLUE, 0.12)
    d.hatch(deck, angle=10, gap=3.0, side="bottom", alpha=0.5)
    return d


def server_rack(seed=47, crossed=False):
    """A data centre: two server cabinets side by side, units with green lights and vents, little feet."""
    d = Drawing(seed)
    for ox in (-16, 16):
        body = np.array([(ox - 15, 6), (ox + 15, 6), (ox + 15, 100), (ox - 15, 100), (ox - 15, 6)])
        d.poly(body[:-1])
        for i in range(5):
            y = 14 + i * 17
            d.rrect(ox - 11, y, 22, 13, 1.5, main=False)
            d.dot(ox - 6, y + 6.5, 1.8, color=GREEN, highlight=False)
            for k in range(3):
                d.path([ox + k * 3.5, ox + k * 3.5], [y + 3, y + 10], 0.9)
        d.path([ox - 12, ox - 12], [6, 0], 2.4); d.path([ox + 12, ox + 12], [6, 0], 2.4)
        if ox > 0:
            d.hatch(body, side="right", gap=2.6)
    if crossed:
        d.path([-40, 40], [-4, 106], 3.6, RED, "mark", wob=0.3)
        d.path([-40, 40], [106, -4], 3.6, RED, "mark", wob=0.3)
    return d


def person_glyph(seed=48, color=INKC, mask=False, crossed=False):
    """A tiny person for counting grids (head and shoulders), so '100 customers' reads as people, not dots.
    mask=True: a con man, a red eye-mask with two holes across the face."""
    d = Drawing(seed)
    d.ellipse(0, 66, 17, 17, main=True, color=color)
    d.curve([(-30, 0), (-28, 26), (-14, 42), (0, 45), (14, 42), (28, 26), (30, 0)], 2.6, color, "outline")
    if mask:
        m = np.array([(-20, 74), (20, 74), (19, 60), (5, 59), (0, 64), (-5, 59), (-19, 60), (-20, 74)])
        S = type(d.strokes[0])
        d.strokes.append(S(m[:, 0], m[:, 1], 0, RED, "fill", 0.9))
        a = np.linspace(0, 6.3, 20)
        for sx in (-1, 1):
            d.strokes.append(S(sx * 9 + 4.5 * np.cos(a), 67 + 3.2 * np.sin(a), 0, "#f1e8d5", "fill"))
    if crossed:
        d.path([-26, 26], [10, 90], 3.0, RED, "mark", wob=0.3)
        d.path([-26, 26], [90, 10], 3.0, RED, "mark", wob=0.3)
    return d


def mask(seed=49):
    """A masquerade mask on a stick: the eye-holes and the stick are what name it."""
    d = Drawing(seed)
    pts = np.array([(-44, 70), (-30, 82), (-10, 80), (0, 72), (10, 80), (30, 82), (44, 70),
                    (36, 52), (14, 50), (0, 58), (-14, 50), (-36, 52), (-44, 70)])
    d.curve(pts, 2.6, kind="outline", n=80)
    for sx in (-1, 1):
        d.curve([(sx * 8, 66), (sx * 18, 72), (sx * 30, 68), (sx * 20, 60), (sx * 8, 66)], 2.2, n=30)
    d.path([30, 44], [52, 0], 2.8, kind="outline")
    d.tint(pts, RED, 0.5)
    return d


def price_tag(seed=50, text="FREE"):
    """A shop tag: pointed end with a hole and a string; the hole + string make it a tag, not a box."""
    d = Drawing(seed)
    t = d.poly([(-40, 30), (20, 30), (40, 50), (20, 70), (-40, 70)])
    d.ellipse(24, 50, 4)
    d.curve([(24, 50), (34, 66), (46, 74), (40, 90)], 1.6)
    d.tint(t, YELLOW, 0.4)
    d.path([-32, -6], [58, 58], 1.4); d.path([-32, 0], [44, 44], 1.4)
    return d


def parcel(seed=51):
    """A cardboard box, three-quarter view from above: three faces, packing tape over the top, a label."""
    d = Drawing(seed)
    front = d.poly([(-40, 0), (14, 0), (14, 52), (-40, 52)])
    side = d.poly([(14, 0), (40, 16), (40, 68), (14, 52)])
    top = d.poly([(-40, 52), (14, 52), (40, 68), (-14, 68)])
    d.poly([(-17, 52), (-3, 52), (23, 68), (9, 68)], main=False)                      # tape
    d.path([-17, -17], [52, 38], W_DET); d.path([-3, -3], [52, 38], W_DET)
    d.rrect(-34, 10, 20, 14, 1.5, main=False)                                       # label
    d.text_lines(-31, 20, 14, 2, 5, 0.8)
    d.tint(np.vstack([front, side[1:], top[1:]]), "#c08a4f", 0.25)
    d.hatch(side, angle=60, gap=2.6)
    return d


def magnifier(seed=52):
    """A magnifying glass: round lens with a glint, thick handle at 45 degrees."""
    d = Drawing(seed)
    d.ellipse(-8, 62, 30, main=True)
    h = d.poly([(12, 40), (18, 46), (44, 14), (36, 8)])
    d.curve([(-26, 66), (-22, 78), (-12, 84)], 2.0, kind="mark")                    # glint
    d.ellipse(-8, 62, 25)
    d.hatch(h, angle=-45, gap=2.2)
    return d


def clipboard(seed=53, ticks=3):
    """A clipboard: board, metal clip at the top, checklist rows."""
    d = Drawing(seed)
    board = d.rrect(-32, 0, 64, 92, 5)
    clip = d.rrect(-14, 84, 28, 14, 3)
    d.poly([(-32 + 6, 6), (26, 6), (26, 80), (-26, 80)], main=False)
    d.ellipse(0, 94, 3)
    d.hatch(clip, gap=2.0)
    for i in range(4):
        y = 68 - i * 15
        d.rrect(-20, y - 4, 8, 8, 1.5, main=False)
        if i < ticks:
            d.path([-20, -17, -10], [y, y - 4, y + 6], 1.8, GREEN, "mark")
        d.path([-6, 18], [y, y], 1.0)
    d.tint(board, "#c08a4f", 0.22)
    return d


def terminal(seed=54, prompt=True):
    """A code window: title bar with three dots, a prompt arrow and a cursor block."""
    d = Drawing(seed)
    w = d.rrect(-46, 10, 92, 70, 5)
    for k, c in enumerate((RED, YELLOW, GREEN)):
        d.dot(-38 + k * 7, 74, 2.4, color=c, highlight=False)
    d.path([-46, 46], [68, 68], W_DET)
    if prompt:
        d.path([-38, -30, -38], [56, 50, 44], 2.2, INKC, "mark")
        d.path([-26, 6], [44, 44], 1.2)
        d.text_lines(-38, 34, 60, 2, 9, 1.0)
        d.strokes.append(type(d.strokes[0])(np.array([10, 16, 16, 10, 10.]), np.array([42, 42, 50, 50, 42.]), 0,
                                            INKC, "fill"))
    d.tint(w, INKC, 0.06)
    return d


def padlock(seed=55, locked=True):
    """A padlock: U shackle, solid body, keyhole."""
    d = Drawing(seed)
    d.ellipse(0, 62, 18, 22, main=True, a0=0, a1=180)
    d.path([-18, -18], [62, 46], 2.6, kind="outline"); d.path([18, 18], [62, 50 if locked else 70], 2.6, kind="outline")
    b = d.rrect(-28, 4, 56, 46, 6)
    d.dot(0, 30, 4.5, highlight=False)
    d.poly([(-2.5, 29), (2.5, 29), (4, 16), (-4, 16)], main=False)
    d.tint(b, YELLOW, 0.4)
    d.hatch(b, side="right", gap=2.6)
    return d


def shield(seed=56, mark="check"):
    """A shield (protection): flat top, curved sides to a point, with a tick."""
    d = Drawing(seed)
    s = d.curve([(-34, 92), (0, 100), (34, 92), (32, 50), (18, 18), (0, 2), (-18, 18), (-32, 50), (-34, 92)],
                2.6, kind="outline", n=80)
    pts = np.array([(-34, 92), (0, 100), (34, 92), (32, 50), (18, 18), (0, 2), (-18, 18), (-32, 50)])
    if mark == "check":
        d.path([-14, -3, 18], [52, 38, 70], 4.0, GREEN, "mark", wob=0.3)
    d.curve([(-26, 86), (0, 92), (26, 86), (24, 50), (0, 12), (-24, 50), (-26, 86)], 1.0, n=60)
    d.tint(pts, BLUE, 0.2)
    return d


def banknote(seed=57, symbol="£"):
    """A banknote straight on: rectangle, inner border, a portrait oval and big currency marks in the corners."""
    d = Drawing(seed)
    n = d.rrect(-46, 20, 92, 50, 3)
    d.ellipse(0, 45, 12, 15)
    d.ellipse(0, 50, 4); d.curve([(-7, 34), (0, 41), (7, 34)], 1.0)
    for sx in (-1, 1):                                                                # pound signs
        x = sx * 30
        d.curve([(x + 4, 58), (x + 1, 61), (x - 2, 57), (x - 2, 46), (x - 4, 42), (x + 5, 42)], 1.6, GREEN, "mark")
        d.path([x - 5, x + 2], [51, 51], 1.4, GREEN, "mark")
    d.rrect(-41, 25, 82, 40, 2, main=False)
    d.tint(n, GREEN, 0.25)
    return d


def warning(seed=58):
    """A warning sign: rounded triangle with an exclamation mark."""
    d = Drawing(seed)
    t = d.poly([(0, 92), (44, 10), (-44, 10)])
    d.path([0, 0], [70, 38], 4.0, INKC, "mark", wob=0.2)
    d.dot(0, 26, 3.6, highlight=False)
    d.tint(t, YELLOW, 0.55)
    return d


def chat_card(seed=59, color=BLUE, attack=False):
    """One example message: a speech bubble with text; an attack carries a mask badge on its corner."""
    d = Drawing(seed)
    b = d.rrect(-44, 24, 88, 56, 10)
    d.path([-26, -32, -14], [24, 8, 24], 2.6, kind="outline")
    d.text_lines(-34, 66, 64 if not attack else 46, 3, 12, 1.4, color)
    d.tint(b, color, 0.14)
    if attack:
        badge = d.ellipse(32, 76, 20, main=False, lw=2.2)
        d.strokes.pop()
        d.occlude(badge); d.ellipse(32, 76, 20, main=True, lw=2.2)
        m = mask(seed + 1)
        for st in m.strokes:
            st.x = st.x * 0.4 + 32
            st.y = (st.y - 66) * 0.4 + 76
            st.lw *= 0.8
        m.strokes = [st for st in m.strokes if st.y.min() > 55]   # drop the stick: it would leave the badge
        for st in m.strokes:
            if st.kind == "fill":                     # a wash would sit under the badge: make it solid
                st.color, st.alpha = "#d79a86", 1.0
        d.strokes += sorted(m.strokes, key=lambda st: st.kind != "fill")  # solid fill first, lines over it
    return d


def card_stack(seed=60, color=BLUE, attack=False, n=4):
    """A pile of example messages, offset and overlapping, so 'thousands of examples' reads as a pile."""
    d = Drawing(seed)
    for i in range(n):
        c = chat_card(seed + 2 * i, color, attack and i == n - 1)
        for st in c.strokes:
            st.x = st.x * 0.8 + (n - 1 - i) * -6
            st.y = st.y * 0.8 + (n - 1 - i) * 8
        if i < n - 1:
            c.strokes = [s for s in c.strokes if s.kind in ("outline", "outline2", "fill")]
        bubble = next(st for st in c.strokes if st.kind == "outline")
        d.occlude(np.column_stack([bubble.x, bubble.y]), color, 0.14)
        d.strokes += c.strokes
    return d


ICONS = {
    "book": dict(fn=book, view="closed, 3/4 from front-right", parts=["spine", "page edges", "cover label"], min_px=90),
    "sealed_book": dict(fn=lambda: book(sealed=True), view="closed, 3/4", parts=["spine", "page edges", "padlock"],
                        min_px=110),
    "open_book": dict(fn=open_book, view="from above the reader", parts=["gutter", "curved pages", "text lines"],
                      min_px=110),
    "sticky_note": dict(fn=sticky_note, view="straight on", parts=["curled corner", "yellow", "lines"], min_px=70),
    "note_stack": dict(fn=note_stack, view="straight on, fanned", parts=["curled corners", "yellow", "overlap"],
                       min_px=90),
    "exam_paper": dict(fn=exam_paper, view="straight on", parts=["ticks and a cross", "circled grade", "name line"],
                       min_px=110),
    "gauge": dict(fn=gauge, view="straight on", parts=["half dial", "ticks", "needle on pivot", "green-red"],
                  min_px=90),
    "laptop": dict(fn=laptop, view="3/4 front, from above", parts=["hinged screen", "key rows", "trackpad"],
                   min_px=100),
    "server_rack": dict(fn=server_rack, view="straight on", parts=["stacked units", "lights", "vents"], min_px=100),
    "no_data_centre": dict(fn=lambda: server_rack(crossed=True), view="straight on",
                           parts=["stacked units", "red cross"], min_px=100),
    "person_glyph": dict(fn=person_glyph, view="front", parts=["head", "shoulders"], min_px=28),
    "attacker_glyph": dict(fn=lambda: person_glyph(mask=True), view="front", parts=["head", "shoulders", "red mask"],
                           min_px=48),
    "mask": dict(fn=mask, view="front", parts=["eye holes", "stick", "red"], min_px=70),
    "price_tag": dict(fn=price_tag, view="straight on", parts=["pointed end", "hole", "string"], min_px=70),
    "parcel": dict(fn=parcel, view="3/4 from above", parts=["three faces", "tape", "label"], min_px=80),
    "magnifier": dict(fn=magnifier, view="front, handle 45 degrees", parts=["round lens", "handle", "glint"],
                      min_px=70),
    "clipboard": dict(fn=clipboard, view="straight on", parts=["clip", "checklist"], min_px=90),
    "terminal": dict(fn=terminal, view="straight on", parts=["three dots bar", "prompt arrow", "cursor"], min_px=100),
    "padlock": dict(fn=padlock, view="front", parts=["shackle", "keyhole"], min_px=60),
    "shield": dict(fn=shield, view="front", parts=["shield outline", "tick"], min_px=70),
    "banknote": dict(fn=banknote, view="straight on", parts=["portrait oval", "currency marks", "green"],
                     min_px=110),
    "warning": dict(fn=warning, view="front", parts=["triangle", "exclamation", "yellow"], min_px=60),
    "chat_card": dict(fn=chat_card, view="front", parts=["bubble tail", "text lines"], min_px=80),
    "attack_card": dict(fn=lambda: chat_card(color=RED, attack=True), view="front",
                        parts=["bubble tail", "text lines", "mask"], min_px=110),
    "card_stack": dict(fn=card_stack, view="front, offset pile", parts=["offset outlines", "bubble"], min_px=100),
}
