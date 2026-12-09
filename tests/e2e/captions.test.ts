/**
 * @fileoverview Karaoke captions on a real page: the page gates pass, and a
 * word takes the highlight colour only once the voice has reached it.
 */
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {join} from 'node:path';
import {after, describe, it} from 'node:test';
import type {FilmSpec} from '../../plugin/skills/video/scripts/shared/contract.ts';
import {missingTools, reel} from '../helpers/cli.ts';
import {builtInFilm} from '../helpers/films.ts';
import {gateOf, qa, workspace} from '../helpers/project.ts';

const ws = workspace();
after(() => ws.dispose());
const skip = missingTools();

/** Five words, said at 1.0, 1.5, 2.0, 2.5 and 3.0 s, highlighted pure red. */
function karaokeFilm(): FilmSpec {
  const text = 'Exports are three times faster';
  const words = text.split(' ').map((word, i) => ({text: word, at: 1 + i / 2}));
  return {
    ...builtInFilm('Karaoke', {
      captionStyle: {mode: 'karaoke', highlight: '#ff0000', sweep: 0},
    }),
    captions: [{at: 0.5, dur: 5, text, words}],
  };
}

/** Counts strongly red pixels in the bottom quarter of a still. */
function redPixels(file: string): number {
  const r = spawnSync(
    'ffmpeg',
    [
      ...['-v', 'error', '-i', file],
      ...['-vf', 'crop=iw:ih/4:0:ih*3/4,format=rgb24'],
      ...['-f', 'rawvideo', '-'],
    ],
    {maxBuffer: 1 << 26},
  );
  if (r.status !== 0) {
    throw new Error(`could not read pixels of ${file}: ${r.stderr}`);
  }
  let n = 0;
  for (let i = 0; i + 2 < r.stdout.length; i += 3) {
    const [red, green, blue] = [r.stdout[i], r.stdout[i + 1], r.stdout[i + 2]];
    if ((red ?? 0) > 180 && (green ?? 255) < 80 && (blue ?? 255) < 80) {
      n++;
    }
  }
  return n;
}

describe('karaoke captions', {skip, timeout: 600_000}, () => {
  const project = ws.project('karaoke', karaokeFilm());

  it('a karaoke film passes the load, determinism and layout gates', async () => {
    const {report} = await qa(project, ['--page-only']);
    for (const id of ['load', 'determinism', 'layout'] as const) {
      assert.equal(gateOf(report, id).status, 'PASS', id);
    }
  });

  it('a word turns the highlight colour only after the voice reaches it', async () => {
    const {code, output} = await reel(project.dir, [
      'stills',
      project.spec,
      '--at',
      '0.9,2.2',
    ]);
    assert.equal(code, 0, output);
    const strip = join(project.dir, 'out', 'strip');
    const before = redPixels(join(strip, 't0.90.jpg'));
    const during = redPixels(join(strip, 't2.20.jpg'));
    assert.ok(before < 20, `no word is said yet, found ${before} red pixels`);
    assert.ok(during > 500, `three words are said, found ${during} red pixels`);
  });
});
