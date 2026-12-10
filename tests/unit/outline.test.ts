/**
 * @fileoverview Contrast of outlined text: a stroke or a shadow halo gives the
 * reader a second edge, and a thick stroke hides the fill. Cases from issue 4
 * (white 24 px captions at weight 800 with a dark outline). Pixels.
 */
import assert from 'node:assert/strict';
import {describe, it} from 'node:test';
import {measureItem} from '../../plugin/skills/video/scripts/qa/layout-checks.ts';
import {
  outlineContrast,
  parseShadows,
  ringOf,
} from '../../plugin/skills/video/scripts/qa/outline.ts';
import type {LayoutItem} from '../../plugin/skills/video/scripts/shared/contract.ts';

const spot = {width: 1280, height: 720, safe: 43.2, t: 1.5, scene: -1};
const WHITE = 'rgb(255, 255, 255)';
const INK = 'rgb(17, 17, 17)';
const CREAM = 'rgb(250, 248, 244)';
const DARK = 'rgb(15, 17, 21)';

function caption(extra: Partial<LayoutItem> = {}): LayoutItem {
  return {
    id: 1,
    parent: null,
    scene: -1,
    text: 'White words with a dark outline',
    opacity: 1,
    x: 300,
    y: 560,
    w: 680,
    h: 40,
    fontSize: 24,
    color: WHITE,
    bg: CREAM,
    clipped: false,
    fontWeight: 800,
    strokeWidth: 0,
    strokeColor: WHITE,
    textShadow: 'none',
    ...extra,
  };
}

const findings = (i: LayoutItem) =>
  measureItem(i, spot, 'overlay').findings.map(f => `${f.status} ${f.key}`);

describe('outlined text contrast', () => {
  it('white words with a 2.2 px dark outline on cream pass: the outline is the edge the reader sees', () => {
    const item = caption({strokeWidth: 2.2, strokeColor: INK});
    const oc = outlineContrast(item);
    assert.ok(oc);
    assert.ok(oc.fillBg < 1.1);
    assert.ok(oc.ratio > 15);
    assert.deepEqual(findings(item), []);
  });

  it('the same words without the outline still fail on cream', () => {
    assert.deepEqual(findings(caption()), ['FAIL ov:1:contrast']);
  });

  it('a 5.8 px dark outline on a dark picture covers the fill: it fails and warns that the outline hides the letters', () => {
    const item = caption({strokeWidth: 5.8, strokeColor: INK, bg: DARK});
    const oc = outlineContrast(item);
    assert.ok(oc?.covered);
    assert.ok((oc?.ratio ?? 99) < 1.2);
    assert.deepEqual(findings(item), [
      'WARN ov:1:outline',
      'FAIL ov:1:contrast',
    ]);
    const msg = measureItem(item, spot, 'overlay').findings[1]?.message ?? '';
    assert.match(msg, /fill to outline .*outline to background/);
  });

  it('a hairline stroke (0.4 px on 24 px) is not a ring and changes nothing', () => {
    assert.equal(ringOf(caption({strokeWidth: 0.4, strokeColor: INK})), null);
  });

  it('a half-transparent stroke is not a ring', () => {
    const item = caption({strokeWidth: 2.2, strokeColor: 'rgba(0, 0, 0, 0.3)'});
    assert.equal(ringOf(item), null);
  });

  it('a four-way shadow outline counts as a ring; a one-sided drop shadow does not', () => {
    const four =
      'rgb(0, 0, 0) 2px 0px 0px, rgb(0, 0, 0) -2px 0px 0px, ' +
      'rgb(0, 0, 0) 0px 2px 0px, rgb(0, 0, 0) 0px -2px 0px';
    assert.equal(ringOf(caption({textShadow: four}))?.source, 'shadow');
    assert.deepEqual(findings(caption({textShadow: four})), []);
    const drop = 'rgb(0, 0, 0) 2px 2px 0px';
    assert.equal(ringOf(caption({textShadow: drop})), null);
  });

  it('a soft dark glow around the words counts when it is wide enough', () => {
    assert.ok(ringOf(caption({textShadow: 'rgb(0, 0, 0) 0px 0px 6px'})));
    assert.equal(
      ringOf(caption({textShadow: 'rgb(0, 0, 0) 0px 0px 1px'})),
      null,
    );
  });

  it('reads the shadow list as Chrome writes it, colours with commas included', () => {
    const s = parseShadows(
      'rgba(0, 0, 0, 0.5) 1px 2px 3px, rgb(9, 9, 9) 0px 0px 4px',
    );
    assert.equal(s.length, 2);
    assert.deepEqual(
      [s[0]?.dx, s[0]?.dy, s[0]?.blur, s[0]?.alpha],
      [1, 2, 3, 0.5],
    );
    assert.equal(s[1]?.blur, 4);
  });

  it('a report from before outlines existed is judged as before', () => {
    const old = caption();
    delete old.strokeWidth;
    delete old.textShadow;
    assert.equal(outlineContrast(old), null);
  });
});
