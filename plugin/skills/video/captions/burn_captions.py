"""Burn phone-size captions onto a vertical film: one caption at a time, a dark tag in the top band, the film's font.

usage: python3 burn_captions.py IN.mp4 CAPTIONS.json OUT.mp4
CAPTIONS.json: {"font": "path.ttf", "captions": [{"from": s, "to": s, "text": "..."}]}
Style (SupportGuard Short rules): Kalam bold, cream #F6EAD2 on brown #33261B at 90 %, centred, top of the tag at
11 % of the height, x-height >= 3.5 % of the width (Kalam bold x-height is 0.53 em: em = 6.8 % of the width),
at most two lines, 0.15 s fade in and out.
"""
import json
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

INK, TAG = (246, 234, 210, 255), (51, 38, 27, 230)


def caption_png(text, font_path, w, out):
    em = int(round(0.068 * w))  # Kalam x-height 0.53 em -> 3.6 % of the width
    font = ImageFont.truetype(font_path, em)
    lines, width = [text], int(0.86 * w)
    for n in range(60, 8, -1):  # the widest wrap that fits: fewest lines
        lines = textwrap.wrap(text, n)
        if max(font.getlength(s) for s in lines) <= width - 2 * int(0.45 * em):
            break
    if len(lines) > 2:
        raise SystemExit(f"caption too long for two lines: {text!r}")
    pad_x, pad_y, gap = int(0.45 * em), int(0.22 * em), int(0.08 * em)
    lh = int(em * 1.12)
    tw = int(max(font.getlength(s) for s in lines)) + 2 * pad_x
    th = lh * len(lines) + gap * (len(lines) - 1) + 2 * pad_y
    img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, tw - 1, th - 1), radius=int(0.28 * em), fill=TAG)
    for i, s in enumerate(lines):
        x = (tw - font.getlength(s)) / 2
        d.text((x, pad_y + i * (lh + gap) - int(0.12 * em)), s, font=font, fill=INK)
    img.save(out)
    return tw, th


def main(src, spec_path, dst):
    spec = json.load(open(spec_path))
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                    "stream=width,height", "-of", "csv=p=0", src],
                                   capture_output=True, text=True).stdout.strip().split(","))
    inputs, chain, last = [], [], "0:v"
    for i, c in enumerate(spec["captions"]):
        png = f"/tmp/cap_{i:02d}.png"
        tw, _ = caption_png(c["text"], spec["font"], w, png)
        a, b = c["from"], c["to"]
        inputs += ["-loop", "1", "-t", f"{b + 0.2:.3f}", "-i", png]
        k = i + 1
        chain.append(f"[{k}:v]format=rgba,fade=t=in:st={a:.3f}:d=0.15:alpha=1,"
                     f"fade=t=out:st={b - 0.15:.3f}:d=0.15:alpha=1[c{k}]")
        chain.append(f"[{last}][c{k}]overlay=x=(W-w)/2:y={int(0.11 * h)}:enable='between(t,{a:.3f},{b:.3f})'[v{k}]")
        last = f"v{k}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, *inputs, "-filter_complex", ";".join(chain),
                    "-map", f"[{last}]", "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", dst], check=True)
    print(dst)


if __name__ == "__main__":
    main(*sys.argv[1:4])
