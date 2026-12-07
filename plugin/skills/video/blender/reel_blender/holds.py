"""Render only the poses where something changes, then play each one until the next change (no bpy).

Stop-motion shots hold most poses: a prop moves on twos and then sits still for seconds. Rendering every pose
renders the same picture again and again. Instead a film records, per pose, the state of everything that can be
seen, renders only the poses where that state changes, and assembles the plate with ffmpeg's concat demuxer,
where each rendered pose lasts until the next change.

    changed_poses     the poses whose state differs from the pose before (pose 1 always)
    missing_poses     changed poses inside a window that have no rendered frame yet
    hold_list         (pose, seconds) for a window of a shot: the frames to play and how long each lasts
    concat_text       the ffconcat file for a hold list
    output_frames     the exact frame count of the encoded window, for ffmpeg's -frames:v

Always pass -frames:v with output_frames: without it every encoded window comes out one frame long, and a film of
twenty windows drifts out of sync with its sound by most of a second.
Pose p is scene frame p, counted from 1, at the plan's fps_poses (12 for stop motion).
"""
import os


def changed_poses(states):
    """Poses (from 1) whose state differs from the pose before; states[i] is pose i + 1 and must compare with ==.

    Pose 1 is always included, so the result is never empty for a shot of at least one pose."""
    out = []
    prev = object()
    for i, s in enumerate(states):
        if i == 0 or s != prev:
            out.append(i + 1)
        prev = s
    return out


def missing_poses(changes, rendered, first=1, last=None):
    """Changed poses in first..last with no rendered frame; rendered is a set of pose numbers on disk."""
    last = last if last is not None else max(changes or [first])
    return [p for p in sorted(changes) if first <= p <= last and p not in rendered]


def hold_list(changes, first, last, fps_poses=12, hold_end=0.0):
    """(pose, seconds) pairs that play poses first..last of a shot from its changed poses.

    The window may start between two changes: it then opens on the last change at or before `first`.
    hold_end adds seconds to the last pose (a held ending). Raises ValueError when no change is at or before
    `first`, which means the change list does not belong to this shot."""
    if last < first:
        raise ValueError("window %d..%d is empty: last must be at least first" % (first, last))
    cs = sorted(set(changes))
    before = [c for c in cs if c <= first]
    if not before:
        raise ValueError("no changed pose at or before pose %d; is pose 1 in the change list?" % first)
    keys = [before[-1]] + [c for c in cs if first < c <= last]
    out = []
    for i, k in enumerate(keys):
        a = max(k, first)
        b = keys[i + 1] if i + 1 < len(keys) else last + 1
        secs = (b - a) / float(fps_poses)
        if i + 1 == len(keys):
            secs += hold_end
        out.append((k, secs))
    return out


def concat_text(holds, frame_path):
    """The ffconcat file for a hold list; frame_path(pose) gives each frame's absolute path.

    The last file is listed twice, as the concat demuxer needs, so its duration is honoured."""
    lines = ["ffconcat version 1.0"]
    for pose, secs in holds:
        lines.append("file '%s'" % _quote(frame_path(pose)))
        lines.append("duration %.6f" % secs)
    if holds:
        lines.append("file '%s'" % _quote(frame_path(holds[-1][0])))
    return "\n".join(lines) + "\n"


def output_frames(first, last, fps_poses=12, fps_out=24, hold_end=0.0):
    """Frames the encoded window must have: (poses + held seconds) at the output rate, rounded."""
    return int(round(((last - first + 1) / float(fps_poses) + hold_end) * fps_out))


def frame_path_in(folder, pattern="%04d.jpg"):
    """A frame_path for concat_text: pose p is folder/pattern % p, made absolute."""
    root = os.path.abspath(folder)
    return lambda pose: os.path.join(root, pattern % pose)


def _quote(path):
    return path.replace("'", "'\\''")
