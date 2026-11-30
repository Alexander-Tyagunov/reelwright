---
name: ink-doodle
description: Draw pen-and-ink doodle explainers in code (no image generation): a stroke engine plus an object library in one house style, revealed stroke by stroke with a pencil on the voice. Use for any doodle, whiteboard or sketchnote-style video, still or scene.
---

# Ink doodle

Status: engine proven by tests (`tests/python/test_tools.py`: hatching inside its shape, deterministic
outlines, placement, reveal order, pencil, every object builds). Style: awaiting the owner's verdict on the
SupportGuard cold-open pilot; until then treat the object library as experimental.

Pen-and-ink drawings made in code, cheap enough to draw a whole film. Four generated reference drawings
(`references/ref_*.jpg`, 760 credits once) set the style; everything after that is drawn by `ink.py`.

## Style rules (derived from the references)
1. **Two passes on main contours**: a bold line, then a thinner second pass a hair off it with its own wobble.
   Inner details thin; hatching thinner still.
2. **Shade by hatching, never fills**: short parallel strokes at about 45 degrees on the shadow side (right and below),
   stopping short of the outline; cross-hatch where darker. Contact shadow (hatched ellipse) under anything on the floor.
3. **Devices are nested rounded rectangles**; screens and papers carry wavy lines for text, never letters. Key words
   are lettered separately with the film's font.
4. **Emphasis by marks**: radiating pop ticks (something happened), zigzag (anger), motion lines; colour only for
   meaning (red blocked, green allowed, blue learning, amber the guard).
5. **People**: big head, dot eyes with a highlight, brows and mouth carry the emotion, hair as clusters of short
   strokes, bodies as simple torsos with a neckline; the same character is always drawn by the same function and seed.
6. **Density**: one focal drawing and 3-6 supporting ones per beat, each tied to a word; no decorative filler
   (seductive details). The page fills up across an act; older beats stay, faded.
7. **Drawing order is reading order**: outline, then details, then marks, then hatching (fast). The pencil tip sits at
   the head of the line; it lifts between objects and is hidden when nothing is drawn.
8. **Timing**: an object is drawn while the words that name it are spoken (0.6-3 s); never draw during the last word
   of a punchline; never an empty page under a voice (`video/doodle/qa_blank.py`).

## API
- `ink.Drawing(seed)`: `outline`, `path`, `rrect`, `ellipse`, `poly`, `curve`, `hatch(poly, side=..., cross=...)`,
  `text_lines`, `pops`, `zigzag`, `floor_shadow`; `place(x, y, scale)` maps it to the page.
- `ink.animate(ax, strokes, start, dur, t, end)` reveals strokes by length (hatching at a third of the cost) and
  returns the pen head; `ink.draw_pencil(ax, head)`.
- `ink_objects.py`: `phone`, `robot`, `person(mood=angry|calm|smug, hair, glasses, suit, hides_note)`, `note(stamp)`,
  `door`, more added per film. Objects are about 100 units tall, origin at the bottom centre.

## Workflow
1. List the objects each beat needs from the script; reuse library objects, add missing ones as functions.
2. Contact sheet of every object at final size against the references; fix proportions before animating.
3. Lay out pages per act on the real line timings; render a 30-40 s pilot for approval before the whole film.
4. Generate new reference drawings only when a whole new style is needed (about 190 credits each with
   gpt-image-2.5-sunburst via the ElevenLabs connector); never generate per-object art for a film.
