# Known issues and how they were solved

Shared knowledge for contributors and agents. Before debugging a rendering or QA problem, look here. When you
solve a new one, add it: symptom, cause, fix, and how to tell it is fixed.

## Rendering

### A second browser tab never returns a screenshot

- **Symptom:** a render with two workers hangs after the first scenes.
- **Cause:** headless Chrome paints only the foreground tab. A screenshot of a background tab waits forever.
- **Fix:** one browser process per render worker. `openFilm` gives every page its own browser.
- **Check:** `reel render` of a three-scene film finishes with two workers.

### The same frame differs by a few pixels between runs

- **Symptom:** an exact-hash comparison of two screenshots of the same time fails; 6 to 20 pixels differ by up
  to 4 levels, at rounded corners.
- **Cause:** Chrome's anti-aliasing depends on which part of a tile it repainted.
- **Fix:** the determinism gate compares pixels with a tolerance: it fails only when more than 40 pixels differ
  by more than 8 levels. A real dependence on history changes thousands of pixels.
- **Do not** try to fix this with `will-change`; it made rasterisation more history-dependent, not less.

### Leader lines of an off-screen plate scene show through, and the determinism gate fails

- **Symptom:** a film with two or more `plate` scenes whose labels have leader lines fails the determinism gate:
  about 130 pixels differ by up to 28 levels (more on longer films). The rendered video is right.
- **Cause:** the leader `<line>` carried `visibility="visible"`. A scene that is off screen is not redrawn, so its
  line kept the geometry and group opacity of its last draw, and the explicit `visible` overrode the `hidden` that
  the scene layer sets, painting a faint stale line over the scene that was on screen.
- **Fix:** the line uses `visibility="inherit"` (or `hidden` when it has no end), so the layer decides.
- **Check:** `reel qa film.json --page-only` passes determinism on a film with two plate scenes; the e2e test
  "two plate scenes with leader labels pass the determinism gate" covers it.
- **Rule:** inside a scene never set `visibility: visible` on a child; hide with the layer and let children
  inherit.

### An image looks one pixel different after other scenes were drawn

- **Symptom:** the determinism gate fails on a scene with a logo; about 500 pixels differ around the image.
- **Cause:** Chrome caches scaled bitmaps of `<img>` and `<canvas>`. A frame drawn at scale 1 can reuse a bitmap
  that was first drawn at a smaller scale.
- **Fix:** never animate the scale of an `<img>` or `<canvas>`. Logos fade and move. The image scene paints the
  picture as a CSS `background-image`, which Chrome repaints exactly, and keeps a hidden `<img>` only to learn
  the natural size.
- **Check:** draw a time, draw other times, draw the first time again; the screenshots match.

### Colours in the MP4 are slightly off

- **Symptom:** white reads as (251, 253, 250); dark backgrounds come out darker than the brand colour.
- **Cause:** converting full-range JPEG screenshots to limited-range BT.709 without accurate rounding.
- **Fix:** the encoder's scale filter sets `in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv`
  with `flags=accurate_rnd+full_chroma_int`, and the stream is tagged BT.709. Colours then land within 2 levels.
- **Check:** encode patches of known colours, decode one frame, compare.

### A plate frame is blank in the capture

- **Symptom:** a `plate` scene shows the background and the labels but no picture in a still or a rendered frame.
  It happens with large frames (a 3840x2160 plate did it in every try) and is rare with small ones, so a small test
  plate hides it.
- **Cause:** `renderAt(t)` is synchronous, but a frame image that has not been fetched and decoded yet paints nothing.
  The screenshot is a race against the load.
- **Fix:** the page publishes `window.__settle()`. A scene that loads pictures registers a settler (`runtime/settle.ts`);
  the plate scene's frame store reports the wanted frame as pending until it is decoded, and rejects with the file name
  when it is missing. Node awaits it through `drawAt` in `browser/film.ts` after every `renderAt`: `frameAt`, the render
  segments, and the determinism, layout and load-draw checks. A film without plates resolves it in the same turn.
- **Also:** the store paints a blob address that it owns, so the CSS background never makes a second request that
  could finish after the capture. It keeps 24 decoded frames and loads 6 ahead, so a plate of thousands of frames does
  not exhaust memory. The live preview does not wait: it keeps the previous frame until the next one is decoded.
- **Do not** call `window.renderAt` from new Node code; call `drawAt`. A path that skips the wait captures blanks only
  on a slow disk or a big plate, which is when it is hardest to notice.
- **Check:** `tests/e2e/plate.test.ts` renders a plate and compares frames with the plate files.

### Labels on hopping characters fail reading time

- **Symptom:** `reel qa --page-only` fails holds with "moves faster than 6% of the short side per second for 100% of its
  time on screen" and "readable (slow enough) for 0 s" for labels that follow characters that hop.
- **Cause:** the label box was glued to the exported point, so it bobbed with every hop. The gate measures the box, and a
  bobbing box is fast even when the character goes nowhere.
- **Fix:** labels have `smooth` (seconds, default 0.6) and `follow` (`both`, `x`, `none`). The box follows a zero-phase
  low-passed copy of the track, computed once at mount, while the dot and the leader end stay on the exact point.
  `follow: "x"` keeps one height clear of the point's highest moment. The gate reports the speed of the box after
  smoothing and clamping. In the 3D scene, put track empties above the highest point of the motion (`blender.md`).
- **Check:** `tests/unit/plate-smooth.test.ts` and the bobbing-track scenario in `tests/e2e/plate.test.ts`.

### Editing one plate re-rendered the whole film

- **Cause:** `projectStamp` hashes every file the spec names, and the render cache key of every scene contains it.
- **Fix:** plate scenes are left out of `projectStamp`. Each plate has its own fingerprint (`core/plate-stamp.ts`:
  `tracks.json` plus the size and modification time of every frame file, never the frame bytes). It goes into the key
  of the plate's scene and of the scene after it, which shows the end of the plate during the transition. Keep plates in
  a `plates/` folder: a plate inside `assets/` is hashed by the folder rule and invalidates every scene again.

### Rendering a second spec overwrote the first film's files

- **Symptom:** `reel render film-desk.json` wrote `out/film.mp4`, replacing the render of `film.json` in the same
  folder, and `qa`, `stills`, `export` and the segment cache were shared the same way.
- **Cause:** every command built its output names from the fixed word `film`, not from the spec's file name.
- **Fix:** `core/outputs.ts` is the one place that names outputs. `film.json` keeps the short names; any other spec
  prefixes its base name (`film-desk.mp4`, `film-desk.qa-report.json`, `film-desk.stills/`, `.film-desk.segments/`).
  A command that needs a file asks `outputsOf(spec.abs, spec.dir)`. Do not write `join(dir, 'out', 'film...')` in a command.
- **Check:** `tests/unit/outputs.test.ts` and the two-specs scenario in `tests/e2e/sound.test.ts`.

### Generated sound: what to know before changing it

- **Where:** `scripts/audio/` (synthesis), `video/soundtrack.ts` (loudness fit and files), `commands/render/sound.ts`.
- **Slow copies:** `Float32Array.from(a, fn)` runs a closure per sample and took 1.8 s for a 90 s track. Use a plain
  `for` loop in anything that touches every sample.
- **Reverb on a pad:** a comb reverb that gets the low notes of a pad makes one channel several dB louder than the other,
  chord by chord. The reverb send is high-passed at 300 Hz and only half of the tail's left-right difference is kept.
- **Cues against the bed:** the bed alone at -14 LUFS leaves cues at about +1 dB over it, and the cue windows of a
  measurement should sit a few dB above the bed windows. The cue bus is raised against the bed; the limiter keeps every
  cue under -2 dBFS and the loudness fit keeps the true peak at or below -1.5 dBTP, also after AAC.
- **What cannot be checked by a program:** whether it sounds good. Tests measure level, peak, timing, balance and
  determinism; a person has to listen once.

### The frame count is one off

- **Symptom:** the probe gate reports 289 frames expected, 290 found.
- **Cause:** `duration * fps` landed on a half frame and two places rounded it differently.
- **Fix:** the runtime rounds the duration to milliseconds before computing frames, and the renderer uses the
  runtime's frame count instead of computing its own.

### Chrome tries to reach the network

- **Symptom:** proxy errors for Google hosts while rendering.
- **Fix:** launch flags turn off background networking, component updates, sync and pings.

## Scenes and layout

### A transition shows two scenes' text on top of each other

- **Symptom:** the motion gate warns about an abrupt change just after a scene boundary.
- **Cause:** the outgoing scene held full opacity and then dropped in two frames while the incoming scene was
  already visible.
- **Fix:** fade-through: the outgoing scene fades over the first half of the overlap, the incoming scene over
  the second half, both on an ease-in-out curve.

### Tiles collapse in portrait

- **Symptom:** metric tiles overlap at 1080x1920.
- **Cause:** `flex: 1 1 0` in a column gives each tile a zero basis.
- **Fix:** use the growing flex rule only in a row. The layout gate catches this class of problem.

### Three metric tiles run past a square frame

- **Symptom:** the layout gate fails the `metric` scene at 1080x1080: the first label and the last chip are
  about 10 px outside the safe area.
- **Cause:** three stacked tiles at full size are taller than a square frame.
- **Fix:** stacked tiles share one size multiplier (`--rw-tile-k`). The scene lowers it in steps until the
  content fits. Landscape rows are not changed.
- **Check:** the template scenario runs every template at 16:9, 1:1, 4:5 and 9:16.

### Hyphens in prose look too wide

- **Symptom:** "error-rate" is drawn with a gap on both sides of the hyphen.
- **Cause:** tabular figures were set on the whole stage. In Inter that feature also swaps in a wider hyphen.
- **Fix:** only numbers that count carry the `rw-num` class. Prose uses proportional figures.

### A code line is smaller than the layout gate allows

- **Cause:** the code scene fitted long lines down to 2.4u, under the 2.6% minimum of the gate.
- **Fix:** the floor is 2.7u. A line that is still too long wraps.

### Typed text was never checked for reading time

- **Symptom:** a typed code scene passes the holds gate although typing ends after the scene.
- **Cause:** the gate knew only about tracks; typing ran in a per-frame function.
- **Fix:** `ctx.settle(el, seconds)` records when a per-frame reveal is complete. Typing always ends before the
  scene's fade, and each line reports its settle time.

### Text is flagged as clipped when it is not

- **Cause:** a heading with tight leading has a scroll height a few pixels over its box.
- **Fix:** `clipped` allows a vertical overshoot of 0.3 of the font size.

## Quality gate

### A text film is "frozen" most of the time

- **Cause:** text holds still while it is read; that is intended.
- **Fix:** the still-time limit for a scene is the larger of `meta.maxHold` and the scene's longest required
  reading hold plus 1.5 s. The frozen-ratio warning starts at 85%.

### A label that follows the picture was judged against "still"

- **Cause:** the holds gate measured seconds without motion, and a tracked label is never still.
- **Fix:** the scene records the label's speed at each plate frame with `ctx.motion`. The label counts as readable
  while it is fully shown and moves slower than `LABEL_MAX_SPEED`, and the gate warns when it is faster for most of its
  time. The speed is the label's own, after clamping to the safe area, so a label held at the edge reads as still.

### Text over a plate passed the contrast check against the wrong colour

- **Cause:** contrast used the computed CSS background, which is the brand colour under the picture.
- **Fix:** a scene can register a backdrop sampler (`runtime/backdrop.ts`). The plate scene samples the mean colour of
  the decoded frame under the text box; a label's own panel still wins, because it is nearer the text. The mean can
  hide a small bright area behind dark text; a `tag` label avoids the question.

### QA passed a film that showed "NaN"

- **Symptom:** a `metric` scene written with `metrics` instead of `items` drew "NaN" and every gate passed.
- **Cause:** scenes did not check their fields, and no gate read the text.
- **Fix:** each scene checks its required and numeric fields when it mounts; the error names the scene, the
  field and any unknown field as the likely typo, and the load gate fails. The layout gate also fails visible
  text that reads `NaN`, `undefined`, `null` or `[object Object]`.

### A scene that throws mid-film was reported by the wrong gate

- **Symptom:** a custom scene that threw at 4 s passed the load gate and crashed a later gate with a stack.
- **Fix:** the runtime guards each scene's frame code and records "scene N (type) threw at t=...". The load gate
  draws every scene at three times and fails with that message. `render` stops with the same line and no stack.

### QA said PASS with no render

- **Fix:** without a video the verdict is `INCOMPLETE` and the exit code is 1. `--page-only` asks for the page
  gates alone. A render older than the spec fails the probe gate.

### The first frame is empty

- **Cause:** every entrance starts from nothing, so frame 0 was the bare background.
- **Fix:** `meta.lead` (0.5 s) skips the start of the first entrance. Export with `--poster auto` for thumbnails.

### A stopped render left Chrome and ffmpeg running

- **Symptom:** after a timeout or Ctrl+C, browser and encoder processes stayed alive and temporary files stayed
  on disk.
- **Fix:** every browser, encoder and server registers with `core/cleanup.ts`. A stop signal runs them all and
  exits with 128 plus the signal number. Chrome is started in its own process group and killed as a group, and
  its temporary folder is inside the profile folder that is removed on close.
- **Check:** the lifecycle scenarios in `tests/e2e`.

## Runtime platform

### The engine uses a Node API that is still marked experimental

- **What:** the local server turns the browser runtime's `.ts` files into JavaScript with
  `module.stripTypeScriptTypes`. Node 24 prints an experimental warning for it; the engine filters that one
  warning out.
- **Why it is used:** it is the only way to serve TypeScript to the browser with no build step and no package
  dependency. Running `.ts` files in Node itself is stable and does not depend on it.
- **Risk:** a later Node release can rename or change the function. `reel doctor` checks it ("type stripping")
  and says so before any render is tried.
- **If it breaks:** `server/transpile.ts` is the only file that calls it.

## Films made in Blender

### The plate brightness check sees only a black run at the first or last frames

- **Symptom:** `reel plate` passes a plate whose first or last frames are too light, or only a little too dark.
- **Cause:** a run at an end has one neighbour, and a step to a new level there (a lamp switched off in the last frames
  of the intro, a light that comes on late) looks the same as a dropout. The 14 good plates of the first film and the
  intro `A0` must stay clean, so an end run is reported only when it is at most 12 frames, near black (at most 8 grey
  levels), flat, below half of its settled neighbour (the frame beyond it agrees within 15%). A dark run of that kind
  that is on purpose is reported too; the message says no fix is needed then.
- **Do:** look at the first and last frame of every plate yourself (the builder opens them as stills), and compare the
  last frame of a shot with the first of the next with `reel cuts` after the render.

### Agents cannot hear sound or watch playback

- **Symptom:** a film that passes every gate has a bed that grates, a cue in the wrong place or motion that stutters.
- **Cause:** agents see stills and numbers. The gates measure loudness and brightness but not taste, and nobody in the
  pipeline plays the film.
- **Do:** the hand-over says so and lists the moments to watch (flagged cuts, findings left, what the critic did not
  check). The owner plays the film once with sound before it goes anywhere.

### A render fault of unknown cause produced black-foreground frames once

- **Symptom:** in one shot, two runs of frames (13 to 19 and 33 to 37) rendered with the foreground black while the
  frames around them were correct.
- **Cause:** not found. The same poses rendered correctly again, and no setting differed.
- **Fix:** `reel plate` lists runs of frames whose brightness leaves the range of both neighbours, so the builder
  re-renders those poses before assembly. The check finds the symptom; it does not prevent the fault.
- **Check:** `tests/unit/plate-brightness.test.ts` runs the check on frames of that shot.

### A film's copy of the Blender library differs from the plugin's

- **Symptom:** a film folder's `lib/reel_blender/` lacked a fix the plugin already had (the open-file check) and
  carried a different `__version__`.
- **Cause:** the copy is made by hand when a film starts and is not refreshed when the plugin changes.
- **Fix:** sync the copy from the plugin, never the other way round:
  `rsync -a --delete --exclude __pycache__ plugin/skills/video/blender/reel_blender/ <films>/lib/reel_blender/`.
- **Check:** `diff -rq plugin/skills/video/blender/reel_blender <films>/lib/reel_blender -x __pycache__` prints
  nothing. A `reel doctor` check is on the later list in `docs/LEARNINGS-film-2.md`.

### Signs and cards a viewer cannot read, and soft blobs in front of the lens

- **Symptom:** the jobs explainer (paper town, published 9 December 2026) was flagged on nine moments by the owner:
  building names with their bottom cut off, data cards ("POPULATION +22M", "TRADE +16M") soft while a puppet behind
  them was sharp, a card cut by the frame edge, a tree in front of a headline card, a data card stuck over a building's
  name, and a puppet or a wall a few centimetres from the lens filling a sixth of the frame as a blur. The lint
  (below) then found the same faults in 94 of 106 shots: 101 hidden texts, 97 texts out of focus, 47 soft
  foregrounds, 38 texts cut by the frame.
- **Causes:**
  1. *Scale-blind f-number.* Rule 15 in references/blender.md said "f/11-f/16" for a desk set seen from 0.55 m. The
     town was seen from 0.15-0.4 m, and depth of field shrinks with the square of the distance: f/9 at 0.17 m held
     about 1 cm sharp, so a card 4 cm behind the focus blurred by a third of its letter height.
  2. *Focus followed the character, not the information.* Each shot's `in_focus` named one puppet; nothing in the
     plan said which text the voice is about, so nothing kept it sharp.
  3. *Name boards behind the roof.* `building()` put the board 0.8 mm in front of the wall while a flat roof's slab
     overhangs 2 mm: from a camera below the roof line the slab covered the lower half of every letter.
  4. *Blocking checked by eye on six-pose strips at preview size.* A 5 % strip thumbnail hides a cut letter and makes
     a foreground blur look like depth.
- **Fix:** `reel_blender.shot_lint` (analytic, no render): per pose every text object is projected (pinhole) for
  frame and size, ray-cast from the lens for anything in front of it, and given its blur circle (thin lens,
  `optics.py`); a 32 x 18 ray grid finds near geometry softer than 14 px covering more than 6 % of the frame.
  `fit_focus` sets focus to the harmonic mean of the nearest and farthest subject *and prominent card* and the f-number
  from `optics.fstop_for` (Blender has no diffraction; cap 48). Boards are the frontmost layer of a facade and sit
  above a flat roof. A film can then "cheat the set" (hide a tree or blank a half-hidden board for one shot) and
  search small orbit / dolly / raise moves of a locked camera, keeping the move with the fewest errors (the jobs
  film's `jt_tools.solve`).
- **Check:** `shot_lint.lint()` reports `ok: true` (no errors) on sampled poses of every shot before it is queued;
  `tests/python/test_optics.py` proves the arithmetic, including this film's numbers.

### The first lint-directed render blurred a whole shot and blanked name boards

- **Symptom:** after the shot lint fixed the nine flagged moments, the re-render showed one town shot entirely out of
  focus (0:27) and a building whose name board was empty in one cut and lettered in the next (2:25); 37 shots had a
  blanked board.
- **Causes:** `fit_focus` used the plan's focus subject even when it was off screen (2 cm behind the lens), and no check
  looked at the picture as a whole when no text was in view. The film's auto-cheat blanked any name board a figure
  stood in front of.
- **Fix:** focus subjects count only in frame, with a fallback to what the frame shows; lint `nothing_sharp`
  (under 1.5 % of the frame within 3 px of focus); a board behind a figure is a warning, never a cheat. Verified on the
  broken shot (0.0 % sharp, caught) and on a wide and a close-up shot that read well (pass).
- **Check:** compare rendered frames before and after against the published cut at the flagged times and at random
  times; never trust the lint alone for a regression it has no rule for.

### A director's budget fitted the owner's cap only on paper

- **Symptom:** the treatment's token budget summed to just under the owner's cap; the treatment step alone then
  used four times its own line.
- **Cause:** the director shrank each step below the measured figures in `film/pipeline.md` to fit the cap.
- **Fix:** `reel-director` keeps the measured figures and states the overrun; the film skill adds up agent token
  reports at each gate and stops for the owner when the spend plus the remaining steps passes the cap.
- **Check:** a treatment whose steps fall below the measured ranges says why, or states the overrun.

## Packaging

### `npm run lint` never finishes

- **Symptom:** `npm run check` stops at the lint step with no output and Biome at full CPU, for as long as you wait.
- **Cause:** `biome.json` included every JSON file under `plugin/`, and Biome does not finish on the ink-doodle icon
  library (`library/tabler.json`, 3.4 MB of generated paths).
- **Fix:** machine-written data stays out of the lint: `!plugin/skills/ink-doodle/library` and the icon lab's
  `icons_ledger.json` in `biome.json` `files.includes`. Exclude new generated data the same way.
- **Check:** `npm run lint` finishes in under a second.

### `npm run check` fails with tsconfig option errors on a fresh clone

- **Symptom:** `error TS6046: Argument for '--lib' option must be ...` and `Unknown compiler option
  'erasableSyntaxOnly'`, on main as well as on a branch.
- **Cause:** `node_modules` is missing, so `tsc` resolves to an older global TypeScript.
- **Fix:** `npm ci` in the repository root (never in `plugin/`).
- **Check:** `npm run check` passes all unit tests.

### The plugin does not install in the Claude app

- **Cause:** a top-level `bin/` folder, or skill frontmatter fields other than `name` and `description`.
- **Fix:** scripts live inside the `video` skill; frontmatter stays minimal.

### A skill cannot find the engine in chat

- **Cause:** chat copies only the skill's own folder into its sandbox.
- **Fix:** the engine lives in `skills/video/`. The other skills refer to it as a sibling folder and, when it is
  not there, say to load the `video` skill and use the path it gives.

- **Layout gate misses a label over its own subject** (film 2, sample A1): a label placed on the tracked note
  passed `reel qa` layout. Add a check that a label's box does not intersect its track's projected bounds.

- **Bridge transfer rewrites MP4 chunks** (film 2): a chunk that starts with an MP4 header grows by 5,875 bytes in
  device_commit_files. Transfer media gzipped and verify md5 after joining.
- **Text overlays have no colour or size option** (film 2): a payoff word ("ALLOWED") can only be a small chip.

## Sound and voice

### The music restarted in the middle of a Short

Seen on the SupportGuard Short (2026-11-29): the owner heard the music stop and start again at about 43 s. The
film was assembled from two parts, and each part had its own generated bed, so the bed restarted at the join.
Fix: a film gets one continuous bed for its full length, made once over the assembled timeline. A composed bed
is generated at the exact film length (`video/references/voice-and-music.md`, rule 13). Never join beds without
a crossfade at a scene break.

### The scratch narration sounded robotic

The first cut of the SupportGuard main video used the system `say` voice as a stand-in, and the owner rejected
the whole video partly for it. A stand-in voice is never shown to the owner as a cut; show the picture silent
with captions, or use the chosen narrator (`voice-and-music.md`).

## Runaway audio mix filled the disk (SupportGuard, 2026-11-29)
An ffmpeg mix with `apad` and no output length ran for 2 minutes at 1,370x speed and wrote a 34.6 GB WAV (50 hours
of padding) into the user's temp folder before it was killed. Rules: every mix that uses `apad`, `aloop` or `-stream_loop`
gets an explicit `-t SECONDS` (or `whole_dur=`); write to the workspace, not the system temp; before a long export check
free space (`df`) and stop under 3 GB. A file deleted through the Claude app's virtual machine stays allocated until
the app quits if the VM still has it open (`sudo lsof +L1`).
