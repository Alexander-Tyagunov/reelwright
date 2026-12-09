/**
 * @fileoverview Checks of `meta.captionStyle` and of caption word times, run
 * when a spec is loaded. Each failure is a `UserError` that names the field
 * and says how to fix it.
 */
import {captionTokens} from '../shared/captions.ts';
import type {Caption, FilmSpec} from '../shared/contract.ts';
import {UserError} from './errors.ts';
import {checkRange} from './validate.ts';

const MODES = ['plain', 'karaoke'];

/** Longest sweep in seconds. A slower highlight lags the voice. */
export const MAX_SWEEP_S = 1;

function checkStyle(style: unknown): void {
  const label = 'meta.captionStyle';
  if (typeof style !== 'object' || style === null || Array.isArray(style)) {
    throw new UserError(`${label} must be an object, e.g. {"mode": "karaoke"}`);
  }
  const s = style as Record<string, unknown>;
  if (s.mode !== undefined && !MODES.includes(String(s.mode))) {
    throw new UserError(
      `${label}.mode must be "plain" or "karaoke", got ${JSON.stringify(s.mode)}`,
    );
  }
  if (s.sweep !== undefined) {
    checkRange(`${label}.sweep`, s.sweep, 0, MAX_SWEEP_S);
  }
  if (s.keep !== undefined && typeof s.keep !== 'boolean') {
    throw new UserError(`${label}.keep must be true or false`);
  }
  if (
    s.highlight !== undefined &&
    (typeof s.highlight !== 'string' || !s.highlight.trim())
  ) {
    throw new UserError(
      `${label}.highlight must be a CSS colour such as "#ffd43b"`,
    );
  }
}

function checkWords(c: Caption, i: number, karaoke: boolean): void {
  const label = `captions[${i}]`;
  if (!Array.isArray(c.words)) {
    if (!karaoke) {
      throw new UserError(`${label}.words must be a list of {text, at}`);
    }
    throw new UserError(
      `${label} ("${c.text}") has no words; karaoke captions need the time ` +
        'of each word, e.g. "words": [{"text": "Exports", "at": 0.4}, ...]. ' +
        'Take the times from a forced aligner or from the text-to-speech ' +
        'service, or set meta.captionStyle.mode to "plain"',
    );
  }
  const start = checkRange(`${label}.at`, c.at, 0, Number.MAX_VALUE);
  const end = start + checkRange(`${label}.dur`, c.dur, 0, Number.MAX_VALUE);
  const spelled = c.words.map(w => w?.text).join(' ');
  if (spelled !== captionTokens(String(c.text)).join(' ')) {
    throw new UserError(
      `${label}.words spell "${spelled}" but its text is "${c.text}"; ` +
        'give one word per space-separated part of the text, in order',
    );
  }
  let last = start;
  for (const [j, w] of c.words.entries()) {
    last = checkRange(`${label}.words[${j}].at`, w.at, last, end);
  }
}

/**
 * Checks `meta.captionStyle` and the `words` of every caption. In karaoke
 * mode every caption needs `words`; their texts must spell the caption's
 * text, and their times must rise and stay inside the caption.
 * @throws UserError naming the field and the fix.
 */
export function checkCaptions(film: FilmSpec): void {
  const style = film.meta?.captionStyle;
  if (style !== undefined) {
    checkStyle(style);
  }
  const karaoke = style?.mode === 'karaoke';
  for (const [i, c] of (film.captions ?? []).entries()) {
    if (karaoke || c.words !== undefined) {
      checkWords(c, i, karaoke);
    }
  }
}
