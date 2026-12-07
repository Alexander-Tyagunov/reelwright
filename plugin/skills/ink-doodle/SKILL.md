---
name: ink-doodle
description: Draw doodle and whiteboard explainers in code (no image generation) from a searchable library of about 5,700 pre-drawn entries (cast of characters, tested hero objects, 5,525 icons redrawn in ink), revealed with a pencil on the voice. Use for any doodle, whiteboard or sketchnote-style video, still or scene.
---

# Ink doodle

Status: engine proven by tests (`tests/python/test_tools.py`: hatching inside its shape, deterministic
outlines, placement, reveal order, pencil, every object builds, every icon builds with its parts and view, line
ink in band at minimum size, occlusion hides lines behind, details drawn before the second pass, blind sheets
and key written, no self-awarded passes). Icons: awaiting the owner's blind check of `references/icon_lab/`. Library proven by 8 more tests (28 in all), including that the cast on screen is re-inked in the house pen
(catalogue complete and current, search ranks the right entry first, every 25th Tabler icon redraws inside its box,
cast composes, logo removed, wipe reveal, page draws a cast member). Style: awaiting the owner's verdict on the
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

## Art direction: own work and library work
A channel is recognized by its look, so the library feeds the work and never sets the look. The split:

**Always our own (the signature layer).** These carry the identity and are never taken from a library:
- the mascot or hero character of a film (SupportGuard: the lantern guard), designed per channel or series;
- the objects the story turns on (the hero icons, blind-tested in the icon lab);
- the house look itself: the pen (two passes, wobble, hatching on the shadow side), the muted palette as washes,
  the paper, the yellow pencil, the stamp marks, the lettering (Kalam), the page grammar (one focal drawing per
  beat, pages that fill and fade);
- the cast choices: which preset plays which role, fixed per channel so viewers meet the same people.

**Library as reference, redrawn in the house pen (the support layer).**
- People: Open Peeps poses supply proportions and contact points (hands on props, heads on necks); every
  character on screen is traced and re-inked (`reink.py`): fine pen lines, colour as washes, hatching, drawn
  stroke by stroke. The library's own brush look never reaches the screen (`peeps.draw_character` is for
  reference sheets only).
- Objects and symbols: Tabler icons only through `tabler_ink.icon` (wobble, two passes, wash, hatch); never the
  raw SVG.

**Budget per beat.** The focal drawing is signature work; library-derived drawings support it and stay under
about a third of what is drawn on the page. If a frame could be dropped unchanged into another channel's video,
redraw its focal element.

## Doodle library (`library/`): look things up before drawing them
Explainer studios work from a house library, not from a blank page: characters and props are drawn once, well,
and reused. The library has three tiers, all searchable through one catalogue:

| Tier | What | Use for |
|---|---|---|
| `cast:` | recurring characters, Open Peeps presets (`cast.py`): pose = what the hands do (laptop, coffee, paper, pointing, arms crossed, shrug), face = emotion | every person on screen |
| `icon:` | hero objects drawn and blind-tested for this style (`icons.py`) | objects the story dwells on |
| `tabler:` | 5,525 objects and symbols, Tabler Icons redrawn in ink (`tabler_ink.py`) | everything else |
| `peeps:` | 138 Open Peeps parts (27 poses, 53 hair, 33 faces, beards, glasses) | composing a new cast member |

- Find: `python3 library/catalog.py search "angry customer"`, or grep `library/catalog.jsonl` (one JSON line per
  entry: id, kind, name, category, tags, licence). Hero icons and cast rank above generic icons on equal matches.
- Draw: `catalog.drawing(id)`; on a page, `Page.peep("con_man", x, y, height, start, dur, flip=True)` for people
  (the re-inked cast, drawn stroke by stroke like everything else), `Page.ink(drawing, ...)` for objects.
  Presets are baked (`cast_inked.json`, `python3 library/cast.py bake` after changing a preset; baking needs
  scipy and scikit-image, drawing does not). `tabler_ink.icon(name, wash=colour, hatch=True)` adds a wash or hatching.
- People are never drawn from primitives any more: hands must hold their props and heads must sit on necks, which
  hand-built figures got wrong (a phone pressed to the chest read as a mug; a note with no hand floated).
- Add a character as a `CAST` preset with tags; add an object only if search finds nothing that reads, and then
  through the icon lab.
- Licences: Open Peeps CC0, Tabler MIT, recorded per entry and in `library/NOTICE.md`. Not used: Excalidraw
  community libraries (licence not stated per item), Quick, Draw! (amateur 20-second drawings).
- Builders (`build_peeps.py`, `tabler_ink.py build`) need `pip install svgpath2mpl` and run only when a source is
  updated; drawing needs only matplotlib, because the geometry is stored ready to draw.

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
