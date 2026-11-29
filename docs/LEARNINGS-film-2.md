# What the second Blender film taught (November 2026)

Source notes for the next skills and references, written while the film is made. Token counts are the ones agents
reported when they finished; the main session cannot read its own use, so its share is given as tool calls only.

## The job

A 78-second stop-motion Short, "What training an AI actually means", for a channel video about fine-tuning a
prompt-injection guard. One Blender film with two cameras per shot: 9:16 for the Short and 16:9 shots reused inside
a 14-minute screen-recorded main video. The second film of a series: the owner made the first film's world his
channel style, so the look was reused, not pitched.

## What the owner decided, in his words

| Gate | His words | What changed |
|---|---|---|
| Treatment, first version | "The look is already decided: the lantern-world series ... Don't render style stills." | Seven pitches and three planned style stills were dropped; the treatment was rewritten inside the series |
| Treatment | "The heap may show '≈280,000 examples · ≈43% attacks' ... drop 'OVERRIDE'." | A picture claim without a source got a sourced fact or was removed |
| Treatment | "Keep the 1.2M cap; if a gate would exceed it, stop and ask me instead of cutting beats." | Budget overruns are a question for the owner, not a silent cut |
| Timing | "trim about 10 words so training starts around 21 s; don't speed up the delivery." | Narration trimmed; the film went from 82 s to 78 s |
| Frame rate | 12 poses a second; the whole video and its charts at 24 fps | No 2-3-2-3 pose holds in a 30 fps edit |

## Process notes

- A series film skips the pitch step. The pipeline still ran it, because the brief did not say "series" and
  the profile's "Recurring motifs" line was not read as a decision. Cost: one discarded treatment (100k tokens).
- The owner's beat table was written before the narration. At 2.3 spoken words a second the narration needed
  8 s more than the table gave; the director re-timed the beats from the words. Time beats from the narration.
- Every on-screen claim needs a fact: the director flagged three picture claims with no source ("piles of attacks",
  "OVERRIDE", "thousands of examples"). Two got sources (the base model's card; the run summary), one was dropped.

## Faults and gaps met

- The film's copy of the Blender library (`films/lib/reel_blender/`) had drifted from the plugin: it lacked the
  open-file check of 0.2.0 and carried a different version string. Synced from the plugin. KNOWN-ISSUES.
- The director planned 80k tokens for its own treatment and 100k–180k per sequence, well below the measured
  figures in `film/pipeline.md` (about 350k; 350k–420k), so the plan fitted the owner's cap on paper. The
  treatment step alone used 331k. Fixed in `reel-director.md` and the film skill's Budget section.
- `npm run check` without `node_modules` falls back to a global, older `tsc` and fails with option errors that
  look like code faults. `npm ci` fixed it. KNOWN-ISSUES.

## Token count at each gate

| Gate | Tokens | Notes |
|---|---|---|
| Facts (brief.md, content.json, REVIEW.md) | main session; about 15 tool calls | |
| Treatment, first version (seven pitches) | 100,139 (reel-director) | discarded: the look was a series decision |
| Treatment, series version | 231,338 (reel-director) | |
| **Total so far** | **331,477 measured, plus the main session** | owner's cap for the film: 1.2M |

## Later (larger changes, not in this run)

- A film module of one film cannot be reused by the next film of a series: `ct_film` reads its own plan and
  project path at import. A series needs builders that take the plan and project as arguments.
- A check that a film's copy of the Blender library equals the plugin's (version and file hashes), for example in
  `reel doctor`, so a drifted copy is found before a render, not after.
- The intake step could read the profile's "Recurring motifs" and ask once whether the film is a series entry,
  before the director writes pitches.

## Sample shot A1 (reel-animator, 2026-11-29)

- A handwriting face drew 1 and capital I as bare strokes ("558121" read as "55812l"): `hand_lettering(flags="1I")`
  now draws a 1's flag and an I's bars. Check digits at 100 % before building on a texture.
- A 9:16 frame at 0.26 m is 116-130 mm wide at table-top scale: a 64 mm note, an 80 mm rack and a 36 mm guard do not
  fit side by side. Put props that must stay clear beside the subject in depth (behind it), not in front: a rack in
  front of the note hid two lines of text from a 7 cm high lens.
- f/16 at 0.25 m gives about 30 mm of field: keep everything read within 30 mm of depth.
- Waiting for the GPU (the LoRA run's "v3 done"): about 40 min of 170 s polls; the build, plan and handover were
  done before it, so no time was lost.
- Tokens: about 200k for A1 (cap 300k), measured as an estimate from the session; 3 check jobs of 4 poses.

## Gate: sample shot A1 (2026-11-29, coordinator's measured numbers)
- Animator agent (Opus): 268,431 tokens measured by the harness, 97 tool calls, 63 min wall clock. Its own
  estimate was ~200k: agents under-estimate by ~25%; budget from measured counts only.
- Running total for the film: ~600k (331k treatment runs + 268k A1), coordinator session not included.
- Re-projection from A1: remaining A2–A3, B, C, D ≈ 650k → over the 1.2M soft cap with coordination counted.
  Applied fallback F1 (LoRA sequence C → chart). Lesson: the first shot carries all new-prop construction (guard,
  note, rack, book, door); later shots should cost less, so measure A2 before applying F2.
- Render: 17.2 s a pose at 9:16 final (M1 Pro), 108 poses ≈ 31 min.
- Director (Opus), shot plan for A2–D4: 118,451 tokens measured, cap given 70k (overran by 70%). Running total
  ~718k. Caps in an agent's prompt are not enforced: give agents smaller scopes, not just lower numbers.

## A2 and A3 (animator, measured by the session)
- Cost: the second and third shots on A1's set were much cheaper than A1 (set, guard, note, stamp, rack reused); new work was the heap, tag, attack note, stub and underlines. About 60k tokens for both.
- A handwriting face may lack glyphs ("≈") or draw them badly ("%" read as "/."): the library now draws both; look at the proof at 100 % before building.
- A dark side of the set: from A2's camera (away from the clip lamp) the same look is much darker than A1's; the heap and tag read, but a bright accent there would need a new light (not added: look kept identical).
- When two notes share a rack, the second must be lifted clear of the first's height on its way to the back slot; a straight slide goes through it.
- Underlines on a card that is switched between faces must hang on a frame empty, not on a face (the face is scaled to 0 when it is not shown).
- A2–A3 animator (Sonnet): 205,463 tokens measured; its own estimate was ~110k (Sonnet under-estimates ~2x).
  Running total ~923k plus the sample builder. Projection with F1 only ≈ 1.6M → applied F2 (training = one
  locked-off shot, cards by replacement, dial notches; same screen time) and F3 (ending reuses the hook's set and
  moves). Sonnet is not cheaper per shot when it iterates more: count tool calls, not model price.
- Bug: write_plan_p1p2.py appended the intensity curve on every re-run (an agent re-ran it to move a camera);
  `reel plan` caught it (points must rise). Generators that rewrite a plan must be idempotent.
- Critic (Opus) on the sample: 81,716 tokens. REJECT, partly wrong: it judged "series consistency" against one
  dark desk preview, but the series' opening world is a dusk sky board. Give the critic the matching shot of the
  earlier film (same sequence or set), not any still. The coordinator checked with one 3-frame side-by-side.
- Engine gap: `reel qa` layout passed a label that covers its tracked subject. A layout check for
  label-over-subject is missing (KNOWN-ISSUES).
- Running total ~1.085M after the critic.

## B (fallback F2: one locked-off shot for three)
- Merging three planned shots into one is cheap when the plan is a script: replace the shot dicts, keep the totals, and generate cues and events from the same constants as the builder (here the montage's arrival poses). Run the plan script twice and compare checksums to prove idempotence.
- A "card by replacement" rig is one root plus one set of replacement faces keyed by (colour, mark, scribble); a switched-off face's children (dot, marks) disappear with its scale, so no per-card object trees are needed. Hide the shared back leg for the poses with no card.
- Reusing the previous shots' helpers (stub hop, stand, world point on a frame, door dark) made the builder one file; build ran clean on the first call. The three-pose check queued behind two long final renders (positions 3 of 3): put the check first or render one still live when the queue is busy.
- A coordinator hold on the final render (look rejected) arrived after the build: keep "build and check" and "queue final" as separate steps so the hold costs nothing.
- Shot B (Sonnet, F2 one-shot, 23 tool calls): 150,453 tokens. Tool-call caps hold better than token caps.
  Running total ~1.235M; fix pass on the sample next. Plan to fit 1.6M: D by key reuse with result and end cards
  as engine overlays, critic re-check on Sonnet, final assembly on Sonnet.
- A1 light pass (fix of the rejected sample, 31 tool calls): the queue's `resume=True` skips frames already on disk, so re-queuing a final over an old plate renders NOTHING new. Move the old frames aside first (or submit with resume=False). Worth a guard in `film.submit` (warn when the out_dir has frames).
- `renderqueue.cancel` only cancels queued jobs; a running job needs its Blender child killed (the runner logs FAILED) and the state written by hand. The runner also leaves when the queue empties, and `submit` does not restart it: call `ensure_runner` after submitting.
- Mean luma barely moves (83 -> 85) when the clip lamp and world are cut 45-55 %: the bright mat grid and the sky board carry the mean, so luma alone is a poor gate for "darker room"; measure regions (set surround, subject) instead.
- A lantern "glows" only when the paper emits warm AND the light it casts lands somewhere: an emissive window plus a hidden soft spot (150 deg, blend 1) for the pool did it; raising the LED alone just burns the windows white (AgX desaturates them).
- A "mystery dark shape" on a card was the hanging stamp block's shadow from the character's own light: ray-cast from the lens around the region first, then check shadow casters between the lights and the card.
- A stamp baked under the writing reads as composited: lay the stamp over the ink with a multiply-darkened red, solid core, pooled edges, broken border.
- Reloading a sequence module resets its BUILDERS; the submodules that add to it must be reloaded after it.
- Light-pass fix (Opus, 32 tool calls): 146,485 tokens. Running total ~1.381M.
- Coordinator approved the look from one 3-pose strip (series-consistent: dusk sky board, guard glow, pencil cue)
  and caught a defect three agents missed: the barred capital I of hand_lettering reads as "Z" at strip scale
  ("Zgnore"). Checks at 100% crop miss glyph confusions that a phone-size view shows: check lettering at the
  delivery size too. Fix + sequence D (F3) given to one agent to save a cold start (~30k).

## SupportGuard: capital I read as Z (2026-11-29)
- Bars added to a handwriting font's capital I at the glyph's bbox read as "Z" on a phone: the font's stem is slanted,
  so the bars meet its opposite ends. `lettering.hand_lettering(flags="I")` now draws the I whole (straight stem,
  level symmetric serifs). Check every flagged glyph at phone size, not only at 100 %.
- Re-making a texture with a default argument changed its size (the customer note had been made with em 6.3 on the
  command line): record the exact command line of each texture next to it.
- `film.register` copies the BUILDERS dict: a module reload after register is silently ignored (old builder runs).
- Submitting shots in a loop that skips failures breaks queue order: stop the loop on the first failure.
- I-fix + sequence D (Opus, 35 tool calls): 158,080 tokens. Blender building done at ~1.539M (hard cap 1.6M).
  Remaining: render time only (free), one lean Sonnet assembly of the two 9:16 parts. 16:9 clips handed to the
  Mac-side session (plates are already on its disk: no transfer, no tokens here).
- Assembly (Sonnet builder, 25 tool calls): 117,528 tokens. Film total ~1.656M: OVER the 1.6M hard cap by ~56k
  (the builder's run, after all Blender work was done). Coordinator fixes after it used engine commands only.
- Transfer defect: device_commit_files alters a file chunk that starts with an MP4 header (+5,875 bytes, same for
  every file), so split MP4s re-join with a different md5. Fix: gzip before split, gunzip after join on the device;
  md5 then matches. Always verify transfers by md5, not by duration.
- Engine: label `offset` is capped at 60 (a 64 made film.json invalid); texts cannot take a custom colour/size, so
  a big green "ALLOWED" needs an engine option.
