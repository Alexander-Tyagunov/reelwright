"""Flag moments where a line is being spoken over an empty page.

usage: python3 qa_blank.py VIDEO.mp4 TIMING.json
Samples every 0.5 s inside each spoken line, measures how much of the frame is ink (differs from the paper), and
prints lines where any sample is below the threshold. An empty page while someone talks reads as a dropped frame.
"""
import json
import subprocess
import sys

import numpy as np

W, H = 320, 180
INK = 0.004   # fraction of pixels that must differ from the paper


def frame(video, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf",
                          f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W).astype(np.float32) if len(raw) == W * H else None


def ink(img):
    # the paper is smooth; ink is dark against a local blur of the page
    k = np.ones(15) / 15
    blur = np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 1, img)
    blur = np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 0, blur)
    return float(((blur - img) > 18)[8:-8, 8:-8].mean())


def main(video, timing):
    bad = 0
    for ln in json.load(open(timing)):
        t, worst = ln["start"] + 0.8, (1.0, 0.0)  # allow the first strokes 0.8 s to land
        while t < ln["start"] + ln["dur"]:
            f = frame(video, t)
            if f is not None:
                worst = min(worst, (ink(f), t))
            t += 0.5
        if worst[0] < INK:
            bad += 1
            print(f"line {ln['id']:>2}: empty page at {worst[1]:.1f} s (ink {worst[0]:.4f})")
    print("ok" if not bad else f"{bad} line(s) over an empty page")


if __name__ == "__main__":
    main(*sys.argv[1:3])
