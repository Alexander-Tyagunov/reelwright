/**
 * @fileoverview The held-pose assembly and voice-first timing of the Blender
 * library, run with python3. Both modules are pure Python, so Blender is not
 * needed; skipped when python3 is missing.
 */
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {join} from 'node:path';
import {describe, it} from 'node:test';

const LIB = join(
  import.meta.dirname,
  '..',
  '..',
  'plugin',
  'skills',
  'video',
  'blender',
);

function python(code: string) {
  const head = `import sys\nsys.path.insert(0, ${JSON.stringify(LIB)})\n`;
  return spawnSync('python3', ['-I', '-c', head + code], {encoding: 'utf8'});
}

const HAVE = spawnSync('python3', ['-I', '-c', 'pass']).status === 0;
const SKIP = HAVE ? false : 'skipped: python3 is needed';

describe('rendering only the poses that change', {skip: SKIP}, () => {
  it('a prop that moves on twos and then sits still renders only its move poses', () => {
    const r = python(
      'from reel_blender import holds as H\n' +
        'xs = [0, 0, 1, 1, 2, 2, 3, 3] + [3] * 40\n' +
        'print(H.changed_poses(xs))',
    );
    assert.equal(r.stdout.trim(), '[1, 3, 5, 7]');
  });

  it('a window that starts mid-hold opens on the last change before it', () => {
    const r = python(
      'from reel_blender import holds as H\n' +
        'print(H.hold_list([1, 10, 30], 20, 35))',
    );
    assert.equal(r.stdout.trim(), '[(10, 0.8333333333333334), (30, 0.5)]');
  });

  it('twenty windows of a 324.5 s film add up to its exact frame count (no drift)', () => {
    const r = python(
      'from reel_blender import holds as H\n' +
        'poses = [163, 179, 220, 255, 115, 182, 267, 149, 335, 295,\n' +
        '         178, 239, 325, 339, 169, 149, 141, 167, 160, 165]\n' +
        'print(sum(H.output_frames(1, p) for p in poses), sum(poses) * 2)',
    );
    const [frames, expected] = r.stdout.trim().split(' ');
    assert.equal(frames, expected);
  });

  it('the concat file lists the last frame twice so its duration is kept', () => {
    const r = python(
      'from reel_blender import holds as H\n' +
        'txt = H.concat_text([(1, 0.5), (4, 1.0)], lambda p: "/p/%04d.jpg" % p)\n' +
        'print(txt.count("/p/0004.jpg"), txt.splitlines()[0])',
    );
    assert.equal(r.stdout.trim(), '2 ffconcat version 1.0');
  });

  it('a change list without pose 1 is refused with what to check', () => {
    const r = python(
      'from reel_blender import holds as H\nH.hold_list([5, 9], 1, 12)',
    );
    assert.notEqual(r.status, 0);
    assert.match(r.stderr, /is pose 1 in the change list/);
  });

  it('missing frames are named before an assembly, not after', () => {
    const r = python(
      'from reel_blender import holds as H\n' +
        'print(H.missing_poses([1, 7, 13, 40], {1, 7}, 1, 30))',
    );
    assert.equal(r.stdout.trim(), '[13]');
  });
});

describe('voice-first timing', {skip: SKIP}, () => {
  const Stderr =
    '[silencedetect] silence_start: 1.26\n' +
    '[silencedetect] silence_end: 1.81 | silence_duration: 0.55\n' +
    '[silencedetect] silence_start: 2.69\n' +
    '[silencedetect] silence_end: 2.92 | silence_duration: 0.23\n' +
    '[silencedetect] silence_start: 14.1\n';

  it('pauses come from silencedetect, and the open silence at the end is dropped', () => {
    const r = python(
      'from reel_blender import voice_timing as V\n' +
        `print(V.parse_silences(${JSON.stringify(Stderr)}))`,
    );
    assert.equal(r.stdout.trim(), '[[1.26, 1.81], [2.69, 2.92]]');
  });

  it('shot lengths are whole poses, so the film total equals the sum of poses', () => {
    const r = python(
      'from reel_blender import voice_timing as V\n' +
        'L = {"a": {"dur": 5.76}, "b": {"dur": 3.17}, "c": {"dur": 2.41}}\n' +
        'tl = V.layout([("S1", ["a", "b"]), ("ID", []), ("S2", ["c"])], L,\n' +
        '              first_lead=0.08, last_tail=1.4, fixed={"ID": 6})\n' +
        'print(sum(s["poses"] for s in tl["shots"]), round(tl["total"] * 12))',
    );
    const [poses, total] = r.stdout.trim().split(' ');
    assert.equal(poses, total);
  });

  it('an event placed after the second pause lands where that phrase starts', () => {
    const r = python(
      'from reel_blender import voice_timing as V\n' +
        'L = {"q": {"dur": 14.2, "pauses": [[1.26, 1.81], [2.69, 2.92]]}}\n' +
        'tl = V.layout([("S1", ["q"])], L, lead=0.25)\n' +
        'print(V.word(tl, "q", 1), V.at(tl, "q", 0), V.end(tl, "q"))',
    );
    // 0.25 + 2.92 = 3.17 s -> pose 39; start 0.25 s -> pose 4; end 14.45 s -> pose 174
    assert.equal(r.stdout.trim(), '39 4 174');
  });

  it('a shot with no lines and no fixed length is refused and named', () => {
    const r = python(
      'from reel_blender import voice_timing as V\n' +
        'V.layout([("ID", [])], {})',
    );
    assert.notEqual(r.status, 0);
    assert.match(r.stderr, /shot ID has no lines and no fixed length/);
  });
});
