/**
 * @fileoverview Karaoke captions: when each word takes the highlight colour,
 * and what a user sees when the caption style or the word times are wrong.
 * Times are film seconds.
 */
import assert from 'node:assert/strict';
import {describe, it} from 'node:test';
import {checkCaptions} from '../../plugin/skills/video/scripts/core/captions.ts';
import {UserError} from '../../plugin/skills/video/scripts/core/errors.ts';
import {
  resolveCaptionStyle,
  wordFill,
} from '../../plugin/skills/video/scripts/shared/captions.ts';
import type {
  Caption,
  CaptionStyle,
  FilmSpec,
} from '../../plugin/skills/video/scripts/shared/contract.ts';

/** "Exports are faster" on screen from 1 s to 3 s, one word every 0.5 s. */
const LINE: Caption = {
  at: 1,
  dur: 2,
  text: 'Exports are faster',
  words: [
    {text: 'Exports', at: 1.1},
    {text: 'are', at: 1.6},
    {text: 'faster', at: 2.1},
  ],
};

function film(captions: Caption[], style?: CaptionStyle): FilmSpec {
  return {meta: {captionStyle: style}, scenes: [], captions};
}

function message(spec: FilmSpec): string {
  try {
    checkCaptions(spec);
  } catch (e) {
    assert.ok(e instanceof UserError, 'must be a UserError');
    return e.message;
  }
  return assert.fail('expected an error');
}

const KARAOKE = {mode: 'karaoke'} as const;

describe('karaoke word timing', () => {
  const words = LINE.words ?? [];
  const style = resolveCaptionStyle(KARAOKE);

  it('a word is not coloured before the voice reaches it', () => {
    assert.equal(wordFill(words, 1, 1.59, style), 0);
  });

  it('the colour crosses a word in 0.15 s from the moment it is said', () => {
    assert.equal(wordFill(words, 1, 1.6, style), 0);
    assert.ok(Math.abs(wordFill(words, 1, 1.675, style) - 0.5) < 1e-9);
    assert.equal(wordFill(words, 1, 1.76, style), 1);
  });

  it('spoken words stay coloured while later words are said', () => {
    assert.equal(wordFill(words, 0, 2.5, style), 1);
  });

  it('with keep false only the word being said is coloured', () => {
    const one = resolveCaptionStyle({...KARAOKE, keep: false});
    assert.equal(wordFill(words, 0, 1.8, one), 0);
    assert.equal(wordFill(words, 1, 1.8, one), 1);
    assert.equal(wordFill(words, 2, 2.9, one), 1);
  });

  it('a sweep of 0 colours the whole word at its first frame', () => {
    const snap = resolveCaptionStyle({...KARAOKE, sweep: 0});
    assert.equal(wordFill(words, 2, 2.1, snap), 1);
  });
});

describe('checking karaoke captions in a spec', () => {
  it('a karaoke caption with word times inside it is accepted', () => {
    assert.doesNotThrow(() => checkCaptions(film([LINE], KARAOKE)));
  });

  it('plain captions without word times are accepted as before', () => {
    const {words: _words, ...plain} = LINE;
    assert.doesNotThrow(() => checkCaptions(film([plain])));
  });

  it('a karaoke caption without words names the caption and the fix', () => {
    const {words: _words, ...plain} = LINE;
    const text = message(film([plain], KARAOKE));
    assert.match(text, /captions\[0\] \("Exports are faster"\) has no words/);
    assert.match(text, /set meta\.captionStyle\.mode to "plain"/);
  });

  it('words that do not spell the caption text are refused', () => {
    const words = [
      {text: 'Exports', at: 1.1},
      {text: 'faster', at: 1.6},
    ];
    assert.match(
      message(film([{...LINE, words}], KARAOKE)),
      /words spell "Exports faster" but its text is "Exports are faster"/,
    );
  });

  it('a word said after its caption has gone is refused', () => {
    const words = [
      ...(LINE.words ?? []).slice(0, 2),
      {text: 'faster', at: 3.2},
    ];
    assert.match(
      message(film([{...LINE, words}], KARAOKE)),
      /captions\[0\]\.words\[2\]\.at must be a number from 1\.6 to 3, got 3\.2/,
    );
  });

  it('words out of order are refused', () => {
    const words = [
      {text: 'Exports', at: 1.6},
      {text: 'are', at: 1.1},
      {text: 'faster', at: 2.1},
    ];
    assert.match(
      message(film([{...LINE, words}], KARAOKE)),
      /words\[1\]\.at must be a number from 1\.6 to 3, got 1\.1/,
    );
  });

  it('an unknown mode names the two modes', () => {
    const style = {mode: 'bounce'} as unknown as CaptionStyle;
    assert.match(
      message(film([LINE], style)),
      /meta\.captionStyle\.mode must be "plain" or "karaoke", got "bounce"/,
    );
  });

  it('a sweep longer than 1 s is refused', () => {
    assert.match(
      message(film([LINE], {...KARAOKE, sweep: 2})),
      /meta\.captionStyle\.sweep must be a number from 0 to 1, got 2/,
    );
  });
});
