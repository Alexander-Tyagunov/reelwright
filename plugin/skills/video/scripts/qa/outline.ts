/**
 * @fileoverview Contrast of outlined text. A text with a stroke
 * (`-webkit-text-stroke`) or a halo of `text-shadow` around every side shows
 * the reader two edges: fill against ring, and ring against background. WCAG
 * does not define contrast for that case, so these are the gate's own rules:
 *
 * - A ring counts when it reaches at least {@link OUTLINE_RING_EM} of the font
 *   size beyond the glyph on every side. Then the text reads when either the
 *   fill stands out from the background, or the ring stands out from both:
 *   contrast = max(fill:bg, min(fill:ring, ring:bg)).
 * - A stroke is centred on the glyph's edge, so half of it covers the fill.
 *   When the stroke is at least {@link OUTLINE_COVER_WARN} of the letters'
 *   stem width, little fill is left: the stroke colour is the text colour
 *   (contrast = ring:bg) and the gate warns.
 * - A shadow is drawn behind the fill and never covers it. A one-sided drop
 *   shadow is not a ring.
 */
import type {LayoutItem} from '../shared/contract.ts';
import {contrastRatio, parseColor, type Rgb} from './contrast.ts';
import {OUTLINE_COVER_WARN, OUTLINE_RING_EM} from './thresholds.ts';

/** One parsed `text-shadow` entry. Lengths in pixels. */
export interface Shadow {
  color: string;
  alpha: number;
  dx: number;
  dy: number;
  blur: number;
}

/** A ring around the letters. */
export interface Ring {
  /** CSS colour of the ring. */
  color: string;
  /** How far the ring reaches past the glyph edge, in pixels. */
  reach: number;
  source: 'stroke' | 'shadow';
  /** Stroke width over the stem width (0 for shadows). */
  coverage: number;
}

/** What {@link outlineContrast} found. */
export interface OutlineContrast {
  /** Contrast the reader gets, as `n`:1. */
  ratio: number;
  ring: Ring;
  /** fill:bg, fill:ring and ring:bg. */
  fillBg: number;
  fillRing: number;
  ringBg: number;
  /** True when the stroke covers most of the fill. */
  covered: boolean;
}

function alphaOf(color: string): number {
  const m = color.match(/rgba?\(([^)]*)\)/);
  if (!m?.[1]) {
    return color === 'transparent' ? 0 : 1;
  }
  const parts = m[1].split(/[\s,/]+/).filter(Boolean);
  return parts.length >= 4 ? Number.parseFloat(parts[3] ?? '1') : 1;
}

/**
 * Splits a computed `text-shadow` value into entries. Chrome writes each as
 * `rgb(...) dx dy blur`; the colour may also come last.
 */
export function parseShadows(text: string | undefined): Shadow[] {
  if (!text || text === 'none') {
    return [];
  }
  const out: Shadow[] = [];
  for (const part of text.split(/,(?![^(]*\))/)) {
    const color = part.match(/(rgba?\([^)]*\)|#[0-9a-f]{3,8}|[a-z]+)/i)?.[0];
    const lengths = [
      ...part.replace(/rgba?\([^)]*\)/, '').matchAll(/(-?[\d.]+)px/g),
    ].map(m => Number(m[1]));
    if (!color || lengths.length < 2) {
      continue;
    }
    out.push({
      color,
      alpha: alphaOf(color),
      dx: lengths[0] ?? 0,
      dy: lengths[1] ?? 0,
      blur: lengths[2] ?? 0,
    });
  }
  return out;
}

/**
 * Approximate stem width of a sans-serif face in pixels: about 8% of the
 * font size at weight 400 and 18% at 900.
 */
export function stemWidth(fontSize: number, weight = 400): number {
  const w = Math.min(900, Math.max(100, weight));
  return fontSize * (0.08 + (0.1 * (w - 400)) / 500);
}

function shadowRing(shadows: Shadow[]): Ring | null {
  const solid = shadows.filter(s => s.alpha > 0.5 && parseColor(s.color));
  if (!solid.length) {
    return null;
  }
  // A blur fades out; count about a third of it as solid colour.
  const reach = (along: (s: Shadow) => number) =>
    Math.max(...solid.map(s => along(s) + 0.35 * s.blur));
  const sides = [
    reach(s => s.dx),
    reach(s => -s.dx),
    reach(s => s.dy),
    reach(s => -s.dy),
  ];
  const r = Math.min(...sides);
  return r > 0
    ? {color: solid[0]?.color ?? '', reach: r, source: 'shadow', coverage: 0}
    : null;
}

/**
 * The ring around a text's letters, from its stroke or else its shadows, or
 * null when there is none wide enough to read as a ring.
 */
export function ringOf(item: LayoutItem): Ring | null {
  const min = OUTLINE_RING_EM * item.fontSize;
  const width = item.strokeWidth ?? 0;
  if (
    width > 0 &&
    item.strokeColor &&
    alphaOf(item.strokeColor) > 0.5 &&
    parseColor(item.strokeColor) &&
    width / 2 >= min
  ) {
    return {
      color: item.strokeColor,
      reach: width / 2,
      source: 'stroke',
      coverage: width / stemWidth(item.fontSize, item.fontWeight),
    };
  }
  const shadow = shadowRing(parseShadows(item.textShadow));
  return shadow && shadow.reach >= min ? shadow : null;
}

/**
 * Contrast of an outlined text as the reader sees it, or null when the text
 * has no ring (then the plain fill:bg contrast applies).
 */
export function outlineContrast(item: LayoutItem): OutlineContrast | null {
  const ring = ringOf(item);
  const fill = parseColor(item.color);
  const bg = parseColor(item.bg);
  const rc: Rgb | null = ring ? parseColor(ring.color) : null;
  if (!ring || !fill || !bg || !rc) {
    return null;
  }
  const fillBg = contrastRatio(fill, bg);
  const fillRing = contrastRatio(fill, rc);
  const ringBg = contrastRatio(rc, bg);
  const covered = ring.coverage >= OUTLINE_COVER_WARN;
  const ratio = covered ? ringBg : Math.max(fillBg, Math.min(fillRing, ringBg));
  return {ratio, ring, fillBg, fillRing, ringBg, covered};
}
