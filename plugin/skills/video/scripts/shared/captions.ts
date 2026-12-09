/**
 * @fileoverview Caption styles and the timing of word-by-word (karaoke)
 * captions. Pure functions of film time: no DOM and no Node APIs, so the
 * runtime draws with them and the unit tests check them.
 */
import type {Caption, CaptionStyle, CaptionWord} from './contract.ts';

/** Seconds the highlight takes to cross one word by default. */
export const DEFAULT_SWEEP_S = 0.15;

/** A caption style with every field set. */
export interface ResolvedCaptionStyle {
  mode: 'plain' | 'karaoke';
  /** CSS colour of a spoken word. Empty: the brand accent. */
  highlight: string;
  /** Seconds the colour takes to cross one word. 0 is instant. */
  sweep: number;
  /** True: spoken words stay highlighted. */
  keep: boolean;
}

/**
 * Fills in the defaults of `meta.captionStyle`. The spec loader has already
 * checked the fields, so this does not check them again.
 */
export function resolveCaptionStyle(
  style: CaptionStyle | undefined,
): ResolvedCaptionStyle {
  return {
    mode: style?.mode === 'karaoke' ? 'karaoke' : 'plain',
    highlight: style?.highlight ?? '',
    sweep: style?.sweep ?? DEFAULT_SWEEP_S,
    keep: style?.keep ?? true,
  };
}

/** The words a caption draws: its text split at runs of white space. */
export function captionTokens(text: string): string[] {
  return text.split(/\s+/).filter(Boolean);
}

/**
 * The caption on screen at film time `t`: the first whose span
 * `[at, at + dur)` holds `t`, or null.
 */
export function captionAt(
  captions: readonly Caption[],
  t: number,
): Caption | null {
  return captions.find(c => t >= c.at && t < c.at + c.dur) ?? null;
}

/**
 * How much of word `i` is drawn in the highlight colour at film time `t`,
 * from 0 (none) to 1 (all), measured from the word's left edge. The colour
 * starts at the word's `at` and crosses it in `style.sweep` seconds. With
 * `keep` false a word goes back to 0 when the next word starts.
 */
export function wordFill(
  words: readonly CaptionWord[],
  i: number,
  t: number,
  style: ResolvedCaptionStyle,
): number {
  const word = words[i];
  if (!word || t < word.at) {
    return 0;
  }
  const next = words[i + 1];
  if (!style.keep && next && t >= next.at) {
    return 0;
  }
  if (style.sweep <= 0) {
    return 1;
  }
  return Math.min(1, (t - word.at) / style.sweep);
}
