"""Thin-lens arithmetic for table-top shots (no Blender needed). Lengths in metres unless named _mm.

blur circle on the sensor of a point at depth d with focus at s:  c = f^2 |d - s| / (N d (s - f))
and, solved for the f-number that keeps c under a limit:          N = f^2 |d - s| / (c d (s - f)).
Depth of field shrinks with the square of the distance, so an f-number is only meaningful with a distance: f/11 at
0.55 m is as sharp as f/1.5 at 0.2 m. Choose the f-number from the depths that must be sharp, never from habit.
"""


def blur_m(f, n, s, d):
    """Blur circle diameter on the sensor (m): focal length f, f-number n, focus s, point at depth d."""
    if d <= f or s <= f:
        return float("inf")
    return f * f * abs(d - s) / (n * d * (s - f))


def blur_px(f, n, s, d, sensor_mm, px):
    """Blur circle in pixels when `sensor_mm` of sensor spans `px` pixels."""
    return blur_m(f, n, s, d) * 1000.0 / sensor_mm * px


def fstop_for(f, s, d, max_blur_px, sensor_mm, px):
    """Smallest f-number that keeps depth d within max_blur_px with focus at s."""
    if abs(d - s) < 1e-9:
        return 0.0
    c = max_blur_px / px * sensor_mm / 1000.0
    return f * f * abs(d - s) / (c * d * (s - f))


def focus_between(near, far):
    """Focus distance that splits the blur evenly between a near and a far depth: their harmonic mean."""
    return 2.0 * near * far / (near + far)


def fstop_for_span(f, near, far, max_blur_px, sensor_mm, px):
    """Focus and smallest f-number that hold everything from `near` to `far` within max_blur_px."""
    s = focus_between(near, far)
    return s, max(fstop_for(f, s, near, max_blur_px, sensor_mm, px), fstop_for(f, s, far, max_blur_px, sensor_mm, px))


SHARP_SHARE = 0.015  # share of the frame that must sit within the sharp limit (a small figure in a wide shot is ~1-3 %)


def in_frame(depth, sx, sy, min_depth=0.01):
    """True when a point at camera depth `depth` (m) and normalised view position (sx, sy) is in front of the lens
    and inside the frame. A point behind the lens or beside the frame is no focus subject."""
    return depth > min_depth and 0.0 <= sx <= 1.0 and 0.0 <= sy <= 1.0


def focus_depths(subjects, texts=(), looked_at=None):
    """Depths the focus must hold at one pose. `subjects` are (depth, sx, sy) of the plan's in-focus points; one
    counts only while in frame. `texts` are depths of prominent readable cards in view. With nothing left the focus
    holds what the frame shows (`looked_at`: depths, or a function returning them, called only then; e.g. the 20th
    and 80th percentile of a ray grid), else 0.5 m.
    Jobs film W02d: Pip 2 cm behind the lens set the focus and the whole shot rendered soft."""
    ds = [d for d, sx, sy in subjects if in_frame(d, sx, sy)] + [d for d in texts if d > 0.01]
    if ds:
        return ds
    if callable(looked_at):
        looked_at = looked_at()
    return list(looked_at or [0.5])


def nothing_sharp(sharp_share, limit=SHARP_SHARE):
    """True when too little of the frame is sharp for the eye to land anywhere. 4 % flagged good wides (W01a/W01b,
    a small figure is ~2 %); 1.5 % catches an all-soft frame (W02d measured ~0 %)."""
    return sharp_share < limit

