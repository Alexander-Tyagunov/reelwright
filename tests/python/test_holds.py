"""Proof that held-pose assembly keeps sync: real ffmpeg encodes of held windows. Needs Pillow and ffmpeg.
Run: python3 -m unittest discover -s tests/python -v"""
import os
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "plugin", "skills", "video", "blender"))

from reel_blender import holds as H  # noqa: E402


def frames_of(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                          "stream=nb_read_frames", "-of", "csv=p=0", path], capture_output=True, text=True, check=True)
    return int(out.stdout.strip())


class HeldAssembly(unittest.TestCase):
    def encode(self, tmp, changes, first, last, frames_flag):
        for p in changes:
            Image.new("RGB", (64, 36), (p * 9 % 255, 40, 90)).save(os.path.join(tmp, "%04d.jpg" % p))
        holds = H.hold_list(changes, first, last)
        lst = os.path.join(tmp, "w.txt")
        with open(lst, "w") as f:
            f.write(H.concat_text(holds, H.frame_path_in(tmp)))
        out = os.path.join(tmp, "w_%s.mp4" % frames_flag)
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf", "fps=24,format=yuv420p"]
        if frames_flag:
            cmd += ["-frames:v", str(H.output_frames(first, last))]
        subprocess.run(cmd + ["-c:v", "libx264", "-preset", "veryfast", out], check=True)
        return out

    def test_a_held_window_encodes_to_exactly_two_frames_per_pose(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.encode(tmp, [1, 3, 5, 30, 61], 1, 100, True)
            self.assertEqual(frames_of(out), 200)

    def test_a_window_that_starts_mid_hold_keeps_its_length(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.encode(tmp, [1, 3, 5, 30, 61], 40, 90, True)
            self.assertEqual(frames_of(out), 102)


if __name__ == "__main__":
    unittest.main()
