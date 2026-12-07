"""Voice first: recorded lines set every shot's length and every event's pose (no bpy).

Record and trim the lines, measure each line's length and the pauses inside it (ffmpeg silencedetect), then lay
the lines out in shots. Picture follows the words: an event is placed at a line's start, at a time inside it, or
where a phrase begins after a pause, never at a guessed second.

    parse_silences    [start, end] pairs from ffmpeg's silencedetect output
    layout            the timeline: shots with start, length and poses; lines with their start inside the shot
    at / word / end   the pose of a time inside a line, of the k-th phrase start, of the line's end

A timeline is a plain dict, saved as JSON next to the plan:
    {"fps": 12, "total": s, "shots": [{"id", "start", "dur", "poses", "seq_off", "lines"}],
     "lines": {id: {"shot", "start", "local", "dur", "pauses"}}}
seq_off is the pose offset of the shot inside its sequence (several shots on one set share one timeline); 0 when a
shot is its own sequence. Poses count from 1.
"""
import re

_START = re.compile(r"silence_start: (-?[\d.]+)")
_END = re.compile(r"silence_end: ([\d.]+)")


def parse_silences(stderr):
    """[[start, end], ...] in seconds from `ffmpeg -af silencedetect=noise=-38dB:d=0.16 -f null -` stderr.

    A silence still open at the end of the file has no end and is dropped: it is the line's tail, not a pause."""
    starts = [max(0.0, float(x)) for x in _START.findall(stderr)]
    ends = [float(x) for x in _END.findall(stderr)]
    return [[round(a, 3), round(b, 3)] for a, b in zip(starts, ends)]


def layout(shots, lines, fps=12, gap=0.22, lead=0.25, tail=0.3, first_lead=None, last_tail=None, fixed=None):
    """Lay recorded lines out in shots and return the timeline dict.

    shots: [(shot_id, [line_id, ...]), ...] in film order. lines: {line_id: {"dur": s, "pauses": [[a, b], ...]}}.
    gap is the silence between two lines of one shot, lead the silence before a shot's first line, tail the
    silence after its last. first_lead and last_tail override them for the film's first and last shot (a hook
    wants almost no lead; a looping Short or an end screen wants a longer tail). fixed: {shot_id: seconds} for
    shots without lines, such as a channel ident. Every shot length is rounded to whole poses, so shots join
    without drift."""
    fixed = fixed or {}
    t = 0.0
    out_shots, out_lines = [], {}
    for n, (sid, ids) in enumerate(shots):
        start = t
        if not ids:
            if sid not in fixed:
                raise ValueError("shot %s has no lines and no fixed length; pass fixed={%r: seconds}" % (sid, sid))
            dur = _whole(fixed[sid], fps)
        else:
            x = start + (first_lead if n == 0 and first_lead is not None else lead)
            for i, lid in enumerate(ids):
                if lid not in lines:
                    raise KeyError("line %s of shot %s has no measured length" % (lid, sid))
                if i:
                    x += gap
                ln = lines[lid]
                out_lines[lid] = {"shot": sid, "start": round(x, 3), "local": round(x - start, 3),
                                  "dur": ln["dur"], "pauses": ln.get("pauses", [])}
                x += ln["dur"]
            end_pad = last_tail if n == len(shots) - 1 and last_tail is not None else tail
            dur = _whole(x + end_pad - start, fps)
        out_shots.append({"id": sid, "start": round(start, 4), "dur": dur, "poses": int(round(dur * fps)),
                          "seq_off": 0, "lines": list(ids)})
        t = start + dur
    return {"fps": fps, "total": round(t, 4), "shots": out_shots, "lines": out_lines}


def at(timeline, line, t=0.0):
    """Sequence pose t seconds into a line (t may be negative, or past the line's end)."""
    ln = timeline["lines"][line]
    shot = _shot(timeline, ln["shot"])
    return shot.get("seq_off", 0) + int(round((ln["local"] + t) * timeline["fps"])) + 1


def word(timeline, line, k):
    """Pose where the phrase after the k-th pause of a line starts (k past the last pause gives the last one)."""
    ps = timeline["lines"][line]["pauses"]
    if not ps:
        return at(timeline, line, 0.0)
    return at(timeline, line, ps[min(k, len(ps) - 1)][1])


def end(timeline, line):
    """Pose where a line stops."""
    return at(timeline, line, timeline["lines"][line]["dur"])


def _whole(seconds, fps):
    return round(seconds * fps) / float(fps)


def _shot(timeline, sid):
    for s in timeline["shots"]:
        if s["id"] == sid:
            return s
    raise KeyError("shot %s is not in the timeline" % sid)
