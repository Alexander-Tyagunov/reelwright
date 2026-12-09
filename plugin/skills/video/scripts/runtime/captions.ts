/**
 * @fileoverview The caption line: one subtitle at a time over every scene,
 * drawn whole (`plain`) or word by word in the highlight colour (`karaoke`).
 * What it draws depends only on film time.
 */

import type {ResolvedCaptionStyle} from '../shared/captions.ts';
import {captionAt, captionTokens, wordFill} from '../shared/captions.ts';
import type {Caption, CaptionWord} from '../shared/contract.ts';
import {h} from './dom.ts';
import {round3} from './math.ts';

/** The caption element and its update function. */
export interface CaptionLine {
  /** The caption element, registered as text for the layout gate. */
  readonly el: HTMLDivElement;
  /**
   * Draws the caption for film time `t`.
   * @param t Film time in seconds.
   */
  update(t: number): void;
}

/** Puts one span per word into the caption, for karaoke colouring. */
function fillWords(el: HTMLElement, line: Caption): HTMLElement[] {
  el.textContent = '';
  return captionTokens(line.text).map((word, i) => {
    if (i) {
      el.append(' ');
    }
    const span = h('span', {class: 'rw-cw', 'data-word': word}, word);
    el.append(span);
    return span;
  });
}

/**
 * Creates the caption line.
 * @param captions Subtitle lines, with times in film seconds.
 * @param style The caption style, with defaults filled in.
 */
export function createCaptionLine(
  captions: readonly Caption[],
  style: ResolvedCaptionStyle,
): CaptionLine {
  const karaoke = style.mode === 'karaoke';
  const el = h('div', {
    class: karaoke ? 'rw-caption rw-karaoke' : 'rw-caption',
  });
  el.dataset.rwText = '1';
  if (style.highlight) {
    el.style.setProperty('--rw-highlight', style.highlight);
  }
  let shown: Caption | null = null;
  let spans: HTMLElement[] = [];
  const show = (line: Caption) => {
    const byWord = karaoke && !!line.words;
    spans = byWord ? fillWords(el, line) : [];
    if (!byWord) {
      el.textContent = line.text;
    }
    shown = line;
  };
  return {
    el,
    update(t) {
      const line = captionAt(captions, t);
      el.style.visibility = line ? 'visible' : 'hidden';
      if (line && line !== shown) {
        show(line);
      }
      if (line?.words && spans.length) {
        paintWords(spans, line.words, t, style);
      }
    },
  };
}

/** Sets how far the highlight has crossed each word at film time `t`. */
function paintWords(
  spans: readonly HTMLElement[],
  words: readonly CaptionWord[],
  t: number,
  style: ResolvedCaptionStyle,
): void {
  for (const [i, span] of spans.entries()) {
    const fill = round3(wordFill(words, i, t, style));
    span.style.setProperty('--rw-fill', String(fill));
  }
}
