---
name: watercolour-explainer
description: Make a hand-painted watercolour explainer from AI-generated art. It writes ChatGPT prompts for consistent sprite sheets, cuts the sheets into assets, and animates scenes timed to the voice. Use for a premium storybook look instead of line doodles.
---

# Watercolour explainer

Status: proven on the SupportGuard main video v8 (9:11, 15 scenes, 84 assets cut from 14 ChatGPT images). Tests in
`tests/python/test_tools.py` (class `Watercolour`).

**Image generation.** ChatGPT, run by the owner, paints the art. The agent writes the prompts, checks the results,
cuts the sheets and animates them.

**When to use it:**
- Use this skill for a richer look than `ink-doodle`'s pen lines, when the owner can run about 12 short ChatGPT
  image chats.
- Use `ink-doodle` when no image generation is available.

## 1. Writing the prompts (what worked, and what failed)

`references/chatgpt_prompt_runs.md` is the working prompt. Copy its structure for a new film.

- **One short run per new chat.** Asking for 42 images in one chat failed. After two sheets, ChatGPT reused the
  previous image as a template and merged characters.
- **Attach the first good sheet as the style reference to every later run.** This is what keeps 14 images looking
  like one illustrator painted them.
- **Pack small things into 4x2 sprite sheets.** That means 8 props per image, or the UI pieces on one sheet, which
  makes 12 images instead of 40. Backgrounds and seamless strips are single images.
- **Characters: one person, eight poses, ONE image.**
  - Describe them concretely: age, build, hair, every garment with its colour.
  - Say what they are NOT ("NOT anime, NOT a child, NOT a cartoon villain").
  - Put the poses in a table, one row per cell.
- **No text anywhere.** All labels, numbers and verdicts are lettered in code, so every number on screen stays
  measured. Ask for blank cards, coupons and screens.
- **UI pieces in neutral grey-beige,** tinted per use in code. The tint is set per call (`Stage.ui`); none is built in.
- **Expect deviations and judge them.** A changed pose can be better than the one asked for; keep it if it's good.
  Fix small defects in code rather than re-rolling: a "?" can be dropped with `main_only`, and a logo can be
  painted out.

## 2. Checking what came back

Look at every sheet on a checkerboard before using it. Check:
- 1536x1024;
- a real alpha channel (no painted background);
- the same person in all 8 cells;
- no text;
- strips tile with no visible seam.

Report problems and write a follow-up prompt for only the failed items. Regenerate a whole character sheet, never
one cell.

## 3. Cutting

`python3 scripts/cut_sheets.py SPEC.json SRC OUT`. SPEC names the 8 cells of each sheet; see
`references/supportguard_spec.json`.
- **Cleanup:** each cell keeps its largest blob plus large effect marks, and drops specks.
- **Manifest:** it stores each frame's foot line and centre offset, so poses swap without jumping.

## 4. Animating (`scripts/wc_stage.py`)

A `Stage` per scene, with items timed to the line starts (`L(id)`). It provides:
- `sprite`: the paint-in reveal is a noisy wash front.
  - **Characters:** a 1% breathing bob, irregular blinks, timed pose changes (`poses=[(t, key)]`), and a walk cycle
    (`walk=(x1, t0, t1, frames, fps)`).
  - **Scale:** one scale per sheet cell, so poses keep their size.
- `text`: Kalam lettering that writes on from left to right, wrapping with `max_w` and `\n`.
- `stamp`: verdicts land with a squash.
- `ui`: tinted washes, cards and bubbles.
- `arrow`, `mark`: the tick and the cross.
- `line`: painted graph lines.
- `needle`: a gauge needle rotating on its pivot.
- `backdrop`: a full painted scene for a beat.
- `people_grid`: a 100-person grid with crosses.
- A slow camera push-in over each scene.

**Rules that held up:**
- A big painted room behind the story beats (cold open, guard, replay); plain paper for explanation beats, so numbers
  read.
- Message cards: the card is the prop, and the text is lettered on it at 40 px or more. Stamps sit on the card's
  lower half, never over the text.
- Labels go beside figures, never across a face; titles go on a wash banner at the top.
- Every scene is checked as stills at 30 / 60 / 97 % of its length before the full render.
- `qa_blank` still applies: no blank page under a voice.

## Cost and speed

- **Images:** 14 ChatGPT images, run by the owner on their own plan.
- **Rendering:** about 4 minutes for 9 minutes of video on 2 CPUs (PIL compositing). The doodle engine took about
  70 minutes for the same film.
