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
6. Never an empty page under a voice. Every line has something on screen from its first second: the first line of a
   scene draws the scene's subject (or its question) at once, not when a later line names it. Check with
   `qa_blank.py VIDEO TIMING.json` (samples each spoken line every 0.5 s from 0.8 s in; flags a frame with under 0.4 %
   ink). SupportGuard v1 had two 4-second empty pages, both on a question line that opens a scene.
7. A message appears when it is read aloud, not before: a bubble whose text a voice reads gets the start of that
   reading, so a second bubble does not steal the eye from the first while it is being read.
8. Assembly (`build_main.py FIRST LAST OUT`): gaps 0.32 s between speakers, 0.18 s same speaker, 1.2 s at an act
   break; 1.5 s of music alone before the first line, 2.5 s after the last; each take normalised to -19 LUFS; bed
   21 dB under the speech; scenes cut 0.15 s before their first line; the bed built to the exact length
   (audio/build_bed.py). Master to about -14 LUFS for YouTube at the end, not per part.

## Helpers
`stroke`, `line`, `loop`, `box`, `arrow` (bent), `cross`, `tick`, `bubble` (chat bubble with tail), `stamp`, `text`,
`lantern` (the guard as a doodle of the film's 3D lantern: hipped roof with hanger ring, dark frame around a glowing paper panel, dial with a red needle, big eyes with highlights or happy arcs, wire arms holding red and green stamps; glow and needle options). A recurring character in a doodle film is drawn after its 3D/Short design, not as a generic shape (owner, SupportGuard), `dots` (a grid of circles drawn one by one, some
crossed, crosses rubbed out later: "14 in 100 become 4"). Kalam has no ✓ or ✗: use `tick` and `cross`.
