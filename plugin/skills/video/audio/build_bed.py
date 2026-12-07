"""Build a music bed of an exact length from one track: intro, looped body, outro."""
import json
import subprocess
import sys

import numpy as np

SR = 44100
XFADE = 3.0


def load(path):
    """Return the track as a float32 array of shape (samples, 2)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def align(x, ref, near, search=0.03):
    """Return the sample near `near` whose waveform best matches the samples at `ref`."""
    n, s = int(0.25 * SR), int(search * SR)
    a = x[ref:ref + n, 0]
    best, pos = -np.inf, near
    for p in range(near - s, near + s):
        c = float(a @ x[p:p + n, 0])
        if c > best:
            best, pos = c, p
    return pos


def equal_power(a, b):
    """Crossfade the end of `a` into the start of `b` with an equal-power curve."""
    n = min(len(a), len(b))
    t = np.linspace(0, np.pi / 2, n)[:, None]
    return a[:n] * np.cos(t) + b[:n] * np.sin(t)


def spectrum(x, t, d=3.0):
    """Return a normalised log spectrum of `d` seconds from time `t`."""
    seg = x[int(t * SR):int((t + d) * SR), 0]
    v = np.log1p(np.abs(np.fft.rfft(seg))[::64])
    return v / np.linalg.norm(v)


def outro_entry(x, start, earliest, latest, beat):
    """Return the time in [earliest, latest] that sounds most like the loop start."""
    ref = spectrum(x, start)
    times = np.arange(earliest, latest, beat)
    return float(max(times, key=lambda t: spectrum(x, t) @ ref))


def build(x, plan, total):
    """Return a bed of `total` seconds: intro, whole loops, then the track's own ending."""
    start, length, beat = plan["start"], plan["len"], plan["beat"]
    if total < start + length + 12:  # too short for intro + loop + ending: the track's own opening, faded by the caller
        return x[:int(total * SR)].copy(), [round(start, 2)]
    s = int(start * SR)
    e = align(x, s, int((start + length) * SR))
    body = x[s:e]
    tail_len = len(x) / SR - (start + length)
    fade = int(XFADE * SR)
    out = x[:s].copy()
    out = np.concatenate([out, body])
    # add whole loops until what is left fits inside the track's own ending (the outro is cut from it)
    while total - len(out) / SR > tail_len - XFADE:
        out = np.concatenate([out[:-fade], equal_power(out[-fade:], body[:fade]), body[fade:]])
    remain = total - len(out) / SR
    entry = len(x) / SR - remain - XFADE
    lo = max(start + length, entry - 4 * beat)
    hi = max(lo + beat, min(len(x) / SR - 12, entry + 4 * beat))
    entry = outro_entry(x, start, lo, hi, beat)
    o = align(x, s, int(entry * SR))
    ending = x[o:]
    out = np.concatenate([out[:-fade], equal_power(out[-fade:], ending[:fade]), ending[fade:]])
    return out, [round(start, 2)] + [round(start + k * (length - XFADE), 2) for k in range(1, 20)]


def main(src, plan_path, total, dst):
    """Write a bed of `total` seconds built from `src` to `dst` as WAV."""
    x = load(src)
    out, _ = build(x, json.load(open(plan_path)), float(total))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2",
                    "-i", "-", dst], input=out.astype(np.float32).tobytes(), check=True)
    print(dst, round(len(out) / SR, 2), "s")


if __name__ == "__main__":
    main(*sys.argv[1:5])
