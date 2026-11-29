# Doodles: pencil on cream paper

The explainer style the owner approved for long videos ("Doodle sample is really good", 2026-11-29): a pencil drawing
itself on cream paper, hand lettering in Kalam (OFL), a few colours, drawings that change 12 times a second (on twos at
24 fps, the channel's stop-motion rhythm). It carries a 10-minute dialogue film cheaply: no Blender, a scene renders in
minutes. Library: `${CLAUDE_SKILL_DIR}/doodle/reel_doodle.py` (Python 3, numpy, matplotlib, ffmpeg; fonts: set
`REEL_DOODLE_FONTS` to a folder with kalam-400.ttf and kalam-700.ttf (Kalam, OFL, from Google Fonts; a woff2 converts
with fontTools + brotli). Fonts are not shipped in the plugin.

## Look
- Paper `#f2e9d6` with grain, fibre and a soft vignette; graphite `#3b3631`; red `#b4432e` (blocked, wrong, risk);
  green `#3d7a4f` (allowed, right); blue `#2f4f8a` (customers, the "notes"). No other colours, no gradients, no icons.
- Everything is drawn by a stroke that appears in order: loops overshoot their start, lines bow a little, a faint second
  pencil pass sits beside each stroke. Text is revealed left to right like a pen. Stamps land in one drawing.
- One idea per scene. Words on screen are key terms and numbers only, never the narration.
- No camera moves, no zooms (the owner rejected "jumping" images). A scene changes by drawing, crossing out, fading.

## Building a film
1. Split the script into dialogue lines (`lines.json`: id, speaker, text, section).
2. Write one scene per beat as `draw(c, t, L)`: `L(k)` is line k's start in scene time, so every stroke is cued to the
   words it illustrates. Scenes end by fading their items at the next scene's first line.
3. Lay out with stills before any render: `still(draw, t, png)` at 0.75 of the scene on estimated line times (14
   characters a second), a contact sheet of all scenes; fix overlaps, text running out of boxes, labels on subjects.
4. Record the dialogue; take each line's real duration plus the gap; render every scene with `render(draw, seconds, mp4)`.
5. Staging truth applies here too (handmade.md, check 10): a character reading faces its page.

## Helpers
`stroke`, `line`, `loop`, `box`, `arrow` (bent), `cross`, `tick`, `bubble` (chat bubble with tail), `stamp`, `text`,
`lantern` (the guard as a doodle: eyes open or happy, optional glow), `dots` (a grid of circles drawn one by one, some
crossed, crosses rubbed out later: "14 in 100 become 4"). Kalam has no ✓ or ✗: use `tick` and `cross`.
