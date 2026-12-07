"""Assemble a stretch of the main video: dialogue takes laid out with gaps, doodle scenes timed to the real lines,
music bed (track E) under the speech, one H.264 file.

usage: python3 build_main.py FIRST LAST OUT.mp4 [--still]
Lines without a take (number lines not yet recorded) get a silent placeholder of their estimated length.
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, "/root/film/doodle")
import dl  # noqa: E402
import scenes as S  # noqa: E402

HERE = "/root/film/main"
SR = 44100
LEAD = 1.5          # music alone before the first line
TAIL = 2.5          # after the last line
GAP = 0.32          # between two lines
GAP_SAME = 0.18     # same speaker continues
GAP_SECTION = 1.2   # act break
SPEECH_LUFS = -19.0
BED_UNDER = 21.0    # bed sits this many dB under the speech

SCENES = [  # name, function, first line, last line
    ("cold_open", S.cold_open, 1, 8), ("bot_obeys", S.bot_obeys, 9, 14),
    ("guard_in_front", S.guard_in_front, 15, 18), ("rules_fail", S.rules_fail, 19, 23),
    ("off_the_shelf", S.off_the_shelf, 24, 32), ("dial", S.dial, 33, 38), ("book", S.book, 39, 52),
    ("exam", S.exam, 53, 58), ("training", S.training, 59, 62), ("results", S.results, 63, 68),
    ("drift", S.drift, 69, 77), ("limits", S.limits, 78, 78), ("checklist", S.checklist, 79, 82),
    ("teach_back", S.teach_back, 83, 85), ("replay", S.replay, 86, 89),
]


def run(*a):
    return subprocess.run(a, capture_output=True, text=True, check=True)


def duration(p):
    return float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p).stdout)


def lufs(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float([x for x in r.splitlines() if x.strip().startswith("I:")][-1].split()[1])


def est(text):
    return len(re.sub(r"\[[^\]]*\]|[{}]", "", text)) / 14.0 + 0.3


def layout(lines):
    """Return [(line, start, dur, take or None)], total length."""
    t, out, prev = LEAD, [], None
    for ln in lines:
        take = f"{HERE}/takes/l{ln['id']:02d}.mp3"
        take = take if os.path.exists(take) else None
        if prev is not None:
            t += GAP_SECTION if ln["section"] != prev["section"] else (GAP_SAME if ln["who"] == prev["who"] else GAP)
        d = duration(take) if take else est(ln["text"])
        out.append((ln, t, d, take))
        t += d
        prev = ln
    return out, t + TAIL


def voice_track(lay, total, wav):
    inputs, filters = [], []
    for i, (ln, start, d, take) in enumerate(lay):
        if not take:
            continue
        gain = SPEECH_LUFS - lufs(take)
        inputs += ["-i", take]
        k = len(inputs) // 2 - 1
        filters.append(f"[{k}:a]aresample={SR},aformat=channel_layouts=stereo,volume={gain:.2f}dB,"
                       f"adelay={int(start * 1000)}|{int(start * 1000)}[v{k}]")
    n = len(inputs) // 2
    mix = "".join(f"[v{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,apad=whole_dur={total:.3f}[out]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filters) + ";" + mix,
                    "-map", "[out]", "-t", f"{total:.3f}", wav], check=True)


def bed(total, wav):
    raw = f"{wav}.raw.wav"
    subprocess.run(["python3", "/root/film/music/build_bed.py", "/root/film/music/e.wav", "/root/film/music/loop.json",
                    f"{total:.3f}", raw], check=True)
    gain = SPEECH_LUFS - BED_UNDER - lufs(raw)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                    f"volume={gain:.2f}dB,afade=t=in:d=1.0,afade=t=out:st={total - 2.0:.3f}:d=2.0", wav], check=True)
    os.remove(raw)


def main():
    first, last, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    stills = "--still" in sys.argv
    lines = [ln for ln in json.load(open(f"{HERE}/lines.json")) if first <= ln["id"] <= last]
    lay, total = layout(lines)
    start = {ln["id"]: s for ln, s, _, _ in lay}
    work = f"/tmp/main_{first}_{last}"
    os.makedirs(work, exist_ok=True)
    json.dump([{"id": ln["id"], "start": round(s, 3), "dur": round(d, 3), "take": bool(tk)} for ln, s, d, tk in lay],
              open(f"{work}/timing.json", "w"), indent=1)
    # scenes: each runs from its first line's start (the first scene from 0) to the next scene's start
    parts = [(n, f, a, b) for n, f, a, b in SCENES if a <= last and b >= first]
    bounds = []
    for i, (n, f, a, b) in enumerate(parts):
        s0 = 0.0 if i == 0 else start[max(a, first)] - 0.15
        bounds.append([n, f, s0])
    for i in range(len(bounds)):
        bounds[i].append(bounds[i + 1][2] if i + 1 < len(bounds) else total)
    clips = []
    for n, f, s0, s1 in bounds:
        def L(k, s0=s0):
            if k in start:
                return start[k] - s0
            return (s1 - s0) + 0.2 if k > last else -1.0
        draw = (lambda c, t, f=f, L=L: f(c, t, L))
        if stills:
            dl.still(draw, (s1 - s0) * 0.95, f"{work}/{n}.png")
            continue
        clip = f"{work}/{n}.mp4"
        dl.render(draw, s1 - s0, clip)
        clips.append(clip)
        print(n, round(s1 - s0, 2), flush=True)
    if stills:
        print(json.dumps(bounds and [(n, round(a, 1), round(b, 1)) for n, _, a, b in bounds]))
        return
    with open(f"{work}/list.txt", "w") as fh:
        fh.writelines(f"file '{c}'\n" for c in clips)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{work}/list.txt", "-c", "copy",
                    f"{work}/video.mp4"], check=True)
    voice_track(lay, total, f"{work}/voice.wav")
    bed(total, f"{work}/bed.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{work}/video.mp4", "-i", f"{work}/voice.wav", "-i",
                    f"{work}/bed.wav", "-filter_complex", "[1:a][2:a]amix=inputs=2:normalize=0,alimiter=limit=0.89[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}",
                    out], check=True)
    print("done", out, round(total, 1))


if __name__ == "__main__":
    main()
