---
name: ink-doodle
description: Draw pen-and-ink doodle explainers in code (no image generation): a stroke engine plus an object library in one house style, revealed stroke by stroke with a pencil on the voice. Use for any doodle, whiteboard or sketchnote-style video, still or scene.
---

# Ink doodle

Status: engine proven by tests (`tests/python/test_tools.py`: hatching inside its shape, deterministic
outlines, placement, reveal order, pencil, every object builds, every icon builds with its parts and view, line
ink in band at minimum size, occlusion hides lines behind, details drawn before the second pass, blind sheets
and key written, no self-awarded passes). Icons: awaiting the owner's blind check of `references/icon_lab/`. Style: awaiting the owner's verdict on the
SupportGuard cold-open pilot; until then treat the object library as experimental.

Pen-and-ink drawings made in code, cheap enough to draw a whole film. Four generated reference drawings
(`references/ref_*.jpg`, 760 credits once) set the style; everything after that is drawn by `ink.py`.

## Style rules (derived from the references)
1. **Two passes on main contours**: a bold line, then a thinner second pass a hair off it with its own wobble.
   Inner details thin; hatching thinner still.
2. **Shade by hatching; colour only as a marker wash**: short parallel strokes at about 45 degrees on the shadow side (right and below),
   stopping short of the outline; cross-hatch where darker. Contact shadow (hatched ellipse) under anything on the floor.
   A translucent wash (`tint`) only where colour names the thing (sticky-note yellow, attack red, money green).
3. **Devices are nested rounded rectangles**; screens and papers carry wavy lines for text, never letters. Key words
   are lettered separately with the film's font.
4. **Emphasis by marks**: radiating pop ticks (something happened), zigzag (anger), motion lines; colour only for
   meaning (red blocked, green allowed, blue learning, amber the guard).
5. **People**: big head, dot eyes with a highlight, brows and mouth carry the emotion, hair as clusters of short
   strokes, bodies as simple torsos with a neckline; the same character is always drawn by the same function and seed.
6. **Density**: one focal drawing and 3-6 supporting ones per beat, each tied to a word; no decorative filler
   (seductive details). The page fills up across an act; older beats stay, faded.
7. **Drawing order is recognition order**: silhouette, then the parts that name the object, then texture; the
   second pen pass and hatching come last (`animate` does this per layer). The pencil tip sits at
   the head of the line; it lifts between objects and is hidden when nothing is drawn.
8. **Timing**: an object is drawn while the words that name it are spoken (0.6-3 s); never draw during the last word
   of a punchline; never an empty page under a voice (`video/doodle/qa_blank.py`).

## Recognizable icons (`icons.py`, `icon_lab.py`)
Small objects fail when they are generic boxes and circles (the SupportGuard v6 book was an empty rectangle, the
notes were stacked frames, the customers were dots). Every icon in `icons.py` follows five rules:
1. **Canonical view**: the view people picture and photograph, which shows the most surfaces (Palmer, Rosch &
   Chase 1981): a box or book three-quarter from above, flat things (paper, notes, banknotes) straight on.
2. **At least two diagnostic parts**, named in `ICONS[name]["parts"]`: book = page block on top and side + spine;
   laptop = hinged screen + key rows; clipboard = clip; tag = hole + string; data centre = racks with lights.
   People recognize drawings by these parts, not by their outline (children add them as they learn to draw).
3. **Most telling strokes first**, so the icon reads while it is being drawn (Pixelor, Bhunia et al. 2020):
   author the clip before the board, the handle before the lens's inner ring, the tick before the shield's border.
4. **Overlaps hide what is behind** (`occlude(poly, tint)` before the front shape's outline); without it stacks
   become tangles.
5. **A size floor**: `min_px` per icon on a 1080p frame (people 28 px in a counting grid, papers about 110 px). Line
   ink at that size stays between 8 % and 40 % of the box (`icon_lab.ink_coverage`); outside it is a ghost or a blob.
For counts of people use `person_glyph` (and `attacker_glyph`, a red eye-mask), never circles.

**The lab is how the library learns.** `python3 icon_lab.py sheets OUT` draws three blind sheets in shuffled order
with no names: at film size, at the minimum size, and with only the first 40 % of the ink. A viewer names each
icon; misses go into `icons_ledger.json` with what was seen and what changed (that file is the record the rules
above come from). A pass is recorded only from a person who did not draw the icon (`verdict NAME pass WHO note`);
the agent's own look is logged as findings, never as a pass. Verdicts are tied to a hash of the drawing, so an
edited icon is unreviewed again (`icon_lab.py status`). Latest sheets: `references/icon_lab/`.

## API
- `ink.Drawing(seed)`: `outline`, `path`, `rrect`, `ellipse`, `poly`, `curve`, `hatch(poly, side=..., cross=...)`,
  `text_lines`, `pops`, `zigzag`, `floor_shadow`, `tint(poly, colour)` (wash under the line work),
  `occlude(poly, tint)` (solid fill that hides what is behind; starts a new drawing layer);
  `place(x, y, scale)` maps it to the page.
- `ink.animate(ax, strokes, start, dur, t, end)` reveals strokes by length (hatching at a third of the cost) and
  returns the pen head; `ink.draw_pencil(ax, head)`.
- `ink_objects.py`: `phone`, `robot`, `person(mood=angry|calm|smug, hair, glasses, suit, hides_note)`, `note(stamp)`,
  `door`, more added per film. Objects are about 100 units tall, origin at the bottom centre.
- `icons.py`: 25 small objects with `ICONS[name] = {fn, view, parts, min_px}`: book, sealed_book, open_book,
  sticky_note, note_stack, exam_paper, gauge, laptop, server_rack, no_data_centre, person_glyph, attacker_glyph,
  mask, price_tag, parcel, magnifier, clipboard, terminal, padlock, shield, banknote, warning, chat_card,
  attack_card, card_stack.

## Workflow
1. List the objects each beat needs from the script; reuse library objects, add missing ones as functions.
2. Run the icon lab on any new or changed object (blind sheets at film size, minimum size, first 40 % of ink);
   fix what a viewer cannot name before animating, and log the miss in the ledger.
3. Lay out pages per act on the real line timings; render a 30-40 s pilot for approval before the whole film.
4. Generate new reference drawings only when a whole new style is needed (about 190 credits each with
   gpt-image-2.5-sunburst via the ElevenLabs connector); never generate per-object art for a film.
