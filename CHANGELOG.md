# Changelog

## 0.5.1 (11 December 2026)

- **Focus follows what is on screen** (jobs film, second pass). `fit_focus` counted a focus subject that was off
  screen, so a shot (W02d) focused on Pip 2 cm behind the lens and rendered soft from edge to edge. A subject now
  counts only while it is in front of the lens and inside the frame; with none, prominent cards hold the focus; with
  neither, what the frame shows (20th to 80th percentile of a ray grid). `lint` fails a frame with under 1.5 % of it
  sharp (`nothing_sharp`; 4 % misfired on good wides with a small figure). The rules live in `optics.py`
  (`in_frame`, `focus_depths`, `nothing_sharp`) with regression tests, and `shot_lint` calls them; checked in Blender on
  W02d and W01a, where the fit matches the shipped render. A sign partly behind someone is a warning, one cut by its
  own building an error, and name boards are never blanked to clear a lint error (blender.md rules 43-44).

## 0.5.0 (10 December 2026)

- **The layout gate reads text outlines** (issue #4). A stroke (`-webkit-text-stroke`) or a `text-shadow` halo around
  every side gives the reader a second edge: contrast is now max(fill:bg, min(fill:outline, outline:bg)), so white
  captions with a dark outline over a light picture pass where they failed at 1.06:1. A stroke thick enough to cover
  most of the fill (75 % of the stem width) is judged by its own colour and warns, so a dark outline that swallows white
  letters on a dark picture fails where it passed at 16.6:1. A one-sided drop shadow is not a ring. The layout report
  carries each text's weight, stroke and shadow; failure messages give all three ratios (`qa/outline.ts`,
  references/qa-gates.md "Outlined text"). Unit tests for both cases of the issue, shadows and hairlines; two
  end-to-end scenarios with outlined captions, one that must pass and one that must fail.
- **`npm run check` finishes again.** Biome hung on the ink-doodle icon library (a 3.4 MB generated JSON), so the lint
  step never ended; the library folder and the icon lab's ledger are machine-written data and are now outside the lint,
  and the watercolour example spec is formatted.

## 0.4.0 (10 December 2026)

From the jobs explainer (paper town) and a contributor's captions.

- **Shot lint (Blender films).** `reel_blender.shot_lint` checks a shot from the scene before any render, with the
  pinhole projection, ray casts and the thin-lens blur circle: every text in view must be inside the frame, uncovered,
  sharp for its size and large enough to read, and nothing soft near the lens may cover the picture. `fit_focus` sets
  focus and f-stop from the depths of the subjects and prominent cards. `figures` and `continuity` check puppets
  (sinking, passing through each other, strobing) and cuts (180-degree line, screen order, 30-degree / 20 % jump
  cuts). `optics.py` holds the lens arithmetic, with unit tests. From the jobs explainer, whose published cut had
  unreadable signs and soft cards in 94 of 106 shots (docs/KNOWN-ISSUES.md, references/blender.md rules 38-42).

- **Karaoke captions.** `meta.captionStyle` chooses how `captions` are drawn: `plain` (the line appears whole, as
  before) or `karaoke` (each word changes to the highlight colour when the voice says it). A karaoke caption carries
  `words`, the time of each word; the colour sweeps across a word in `sweep` seconds (default 0.15), and `keep: false`
  highlights only the word being said. The spec loader refuses a karaoke caption without word times, words that do not
  spell the caption, and times that fall outside it or go backwards, and says how to fix each. The highlight is a pure
  function of film time, so the render cache and the determinism gate work as before. Unit tests for the timing and the
  checks; an end-to-end scenario renders stills and checks that a word is coloured only after it is said.

## 0.3.0 (7 December 2026)

Eleven skills now. From the SupportGuard films (a Short restage and a 10-minute dialogue explainer) and the strawberry
explainer with its Short.

- **New skill `ink-doodle`.** Pen-and-ink doodles drawn in code (`ink.py`, `ink_objects.py`, `ink_scene.py`): hatching,
  stamped marks, characters, pages that fill up with lettering and arrows; a recognizable icon library (25 icons, with the
  icon lab that teaches it) and a pre-drawn library of about 5,700 searchable entries used as reference under the house pen.
- **New skill `watercolour-explainer`.** AI-painted sprite sheets turned into an animated explainer.
- **Voice and music.** `video/references/voice-and-music.md`: ElevenLabs v4 narration rules (numbers, speed, whisper
  check), two voices in conversation, choosing and mixing explainer music at least 20 dB under the voices, Google Lyria via
  the Gemini API; `elevenlabs-mcp.md` with measured tool schemas and costs. `video/audio/build_bed.py` builds a music bed of
  any length from an intro, a seamless loop and an outro.
- **Doodle films and Shorts tooling.** `video/doodle/reel_doodle.py`, `qa_blank.py` (no empty page under a voice) and a
  dialogue assembly example; `video/captions/burn_captions.py` for burnt-in Short captions.
- **Teaching and staging rules.** `popular-education.md` (misconception-led dialogue, concrete first, teach-back); staging
  truth (props face the character who uses them; over-the-shoulder inserts); every verdict on screen is a measured one.
- **Proofs for the Python tools** (`npm run test:python`): ink engine, looped bed, empty-page check, captions, doodle
  objects, held-pose assembly.
- Learnings for films 2 and 3; known issues: a runaway audio mix that filled the disk, a transfer checksum defect, label limits.
- **Long narrated films.** `reel_blender.holds` renders only the poses where something visible changes and assembles them with
  ffmpeg's concat demuxer at an exact frame count (without it every shot gained a frame and a 20-shot film drifted 0.7 s off its
  voice). `reel_blender.voice_timing` lays recorded lines out in shots: silencedetect pauses, whole-pose shot lengths, and
  `at`/`word`/`end` poses for events. Both are pure Python with unit tests and an ffmpeg proof. Pipeline section 6 says how.
- **Shorts that support a long video** are written as their own looping story with a cover, a Related video and a one-line
  description (publish skill; youtube-performance rules 13 to 17).
- **AI-use answer corrected.** The reference said AI music and synthetic voices need "Yes"; YouTube's form asks about four
  realistic cases, which background music and voice narration are not. Promotion rules from the channel's own ad numbers.
- `docs/LEARNINGS-film-4.md`: the strawberry explainer and its Short.
- `reel_blender.lettering.hand_lettering` draws a "≈" (two wavy strokes) for faces without the glyph, and a "%" whole when `"%"` is in `flags` (a handwriting face's % read as "/." at 100 %); older textures are unchanged.

## 0.2.0 (27 November 2026)

- **Fixes from a cold-start test.** A fresh session that could read only the installed plugin made a 6-second film in two
  formats and wrote down 25 places where the text failed it; all 25 are fixed in the files they name (they were not re-tested
  by a second cold run). In the engine and the library: `reel chapters` on a film too short for chapters (fewer than three of
  10 s) prints nothing to stdout, says why on stderr and exits 0, and the publish skill says to leave chapters out; the `layout`
  and `holds` gates show SKIP and "no text to measure" for a film with no text instead of a PASS on zero items; `reel` and
  `reel doctor` say how to get Node 24 without changing the system Node (`npm install --prefix <dir> node@24`, then that
  folder's `node_modules/node/bin` first in PATH for every command); `film.build_shot` refuses, with a message that says what to
  do, when the open Blender file has unsaved changes and is not one of the film's own shot files (`force=True` overrides);
  the library's version is the plugin's (it said 0.3.0) and a unit test keeps them equal. In the text: the library loader drops a
  stale `reel_blender` from `sys.modules` and the install step puts the library on the Blender machine; no folder of one owner's
  is named any more; a Short is a first-class case in the publish kit (a 9:16 thumbnail, the vertical export to upload, no
  chapters or end screen); a second format needs a position per format for everything that enters or sits near a frame edge, and
  its own three-pose check; an ident of one or two shots, the frame rate, a fixed medium, the studio profile started from
  remembered remarks, a critic that is not independent, tokens that cannot be measured, plate zips left on the Blender machine,
  a top view, in-focus tracks for a shot with no labels, and why a paper's albedo does not change the picture are all said where
  a reader needs them.

- **Fixes from an independent review.** `reel assemble --shots` with shots left out follows the chosen shots in the sound
  curve; a plan with no shots, a shot id outside `[A-Za-z0-9_-]`, an intro or outro that shares a shot's id, an
  unreadable intro `tracks.json` and a bad `extra-cues.json` entry are errors that name the file and the field.
  `reel plan` warns about a `film_fps` that is not a multiple of `fps_poses` and a plate at another frame rate; `reel
  plan` and `reel assemble` find plates the same way (`--root`). `reel plate` reads a folder with `%` in its name and
  reports a black run at the first or last frames (a dim run or a lamp switched off is not reported). `reel cuts` reads
  only the frames around each cut and tells a file with no audio from an ffmpeg failure. The Blender library honours a
  shot's `plate` folder, reads every text file as UTF-8, `checks.match` no longer divides by zero, and `film.py` is split
  into `plan`, `film_state`, `film_camera`, `film_shot` and `film_queue` with the same public calls.

- **Films made in Blender are the main path.** Three new skills: `film` (intake, six or more look pitches, one real sample
  shot before the rest, a shot plan, animation by sequence, assembly, gates, an independent critic, one fix pass, a
  hand-over that says what nobody saw or heard), `studio` (the owner's profile and look ledger, in his own words) and
  `publish` (title, description with chapters, tags, thumbnail, upload settings, formats per platform, channel art; it
  never uploads). Nine skills now.
- **Two new agents, two changed.** `reel-animator` (Opus) builds one sequence in Blender; `reel-critic` (Opus) reviews a
  film it did not make. `reel-director` writes pitches, treatment and shot plan from the profile and ledger;
  `reel-builder` assembles from the plan. Eight agents now.
- **Blender library.** New modules `film` (plan-driven build, preview strip, check job, final render, tracks,
  status, a second format), `lettering` (hand and printed text as image textures), `stills` (stills, circle check sheet,
  banner crops, watermark cut) and `checks` (edge energy, brightness, match of two frames).
- **An example film project.** `blender/examples/paper_desk/`: one look module, one shot module and a three-shot plan with
  two formats. It shows structure, not a house style, and its plan passes `reel plan`.
- **The plan documents both sides.** `references/shot-plan.md` lists the fields the engine reads and the fields the
  Blender library reads, and says that `reel assemble` uses the sound palette `calm` unless the plan sets
  `sound.engine_palette`.
- **`reel plate` on a partial plate** (a three-pose check) names how many frame files are present and the missing ranges.
- **Shot plan and `reel plan`.** One file plans a film made of rendered plates: poses, plate location, tracks, labels
  with text, sub, line and timing, events, cues, formats, sound curve. `reel plan` checks the schema, totals, reading
  time per label, labels on screen at once, cue kinds and missing plates (a warning), and exits 1 on a failure. Fields the
  engine does not read stay as written, for the 3D side. See `references/shot-plan.md`.
- **`reel assemble`.** Writes the film spec from a plan, the plates and the files beside the plan
  (`label-overrides.json`, `extra-cues.json`, `outro-texts.json`, `brand.json`): `--shots`, `--format 9:16` (plates in
  `plates/<shot>@9x16`), `--intro`, `--outro`, `--no-sound`. A shot's `chapter` is copied to its scene.
- **`reel plate` checks brightness.** Lists runs of frames that are much darker or lighter than the frames before and
  after them, in the whole frame or the lower third, and exits 1: a render that lost its foreground.
- **`reel cuts` and the `cuts` gate.** For each cut, the mean brightness before and after and the rise in momentary
  loudness. The gate only warns; it never fails a film.
- **`reel chapters`.** Chapters from scene starts: the first at 0:00, each at least 10 s, a title is the
  `chapter` of the chapter's first scene that has one, else the label texts of its scenes (about 60 characters), else the
  film title or "Part N". Only the timestamp lines go to stdout, and none when fewer than three chapters fit. A scene may carry `chapter` in the spec; it changes no pixel.
- **Fix: leader lines of plate scenes no longer leak between scenes.** A leader line of a scene that was off screen
  showed through and failed the determinism gate on films with two or more plate scenes with leader labels.
- **Scene type: `plate` (13 built-in types now).** Plays an image sequence rendered elsewhere, for example in
  Blender, as the picture, and draws labels over it that follow points exported per frame: placed by side and
  offset, with a leader line, kept inside the safe area, hidden while the point is not visible, timed in seconds or
  from a named event of the plate. Free `texts` can sit at fixed places. The plate frame comes from the scene time and
  the plate's own rate, so a plate and a film may run at different rates. The data contract is `tracks.json`
  version 1; see `film-spec.md`.
- **Command: `reel plate <tracks.json>`.** Prints rate, frame count, size, length, the tracks with the share of
  frames each is visible, and the events; verifies every frame file and the size of the first frame; exits 1 with
  the missing file named.
- **Decode before capture.** The page publishes `window.__settle()`, and every capture path (stills, render, and the
  gates that draw frames) awaits it after `renderAt`, so a frame image that is not decoded yet is never captured as
  blank. A film without plates pays nothing. The live preview preloads ahead and holds the previous frame while one
  loads.
- **Gates for plates.** Contrast of text over a plate is measured against the plate pixels under the text. The holds
  gate counts a tracked label as readable while it moves slower than 6% of the short side per second and warns when
  it is faster for most of its time. The load gate validates `tracks.json`, label tracks and the first and last frame
  files, and warns when the plate is shorter than its scene.
- **Render cache.** A plate scene's key follows `tracks.json` and the size and modification time of each frame file,
  so editing a plate re-renders its scene and not the others.
- **Engine API.** `ctx.motion(el, profile)` records the speed of text that follows a picture;
  `FilmInfo.warnings` carries load warnings; `registerPreload` lets a scene type load files before it is built.
- **Labels glide.** `smooth` (default 0.6 s) low-passes the path of a label box and `follow` (`both`, `x`, `none`) limits it, so labels on hopping points stay readable while the leader line and dot stay on the exact point.
- **Known limit.** `reel build` refuses a film with a plate scene: a plate is a folder of many files.
- **Generated sound.** `meta.sound` (`true`, or `{ palette, bed, cues, volume, seed, key, tempo, intensity }`) adds a
  quiet bed and cues timed to the picture, computed by a pure-TypeScript synthesiser in `scripts/audio/` (no samples,
  no packages, byte-identical for the same spec). Six palettes: `calm`, `bright`, `tense`, `minimal`, `epic`,
  `storybook`. Cues come from the film (a whoosh at each scene change, a tick where a text block settles, a chime at the
  last scene) and from a scene's own `cues` list (`tick`, `pop`, `whoosh`, `rise`, `chime`, `hit`, `boom`, `sting`),
  including on a `plate` scene, which used to ignore the field. The finished track is -14 LUFS; its true peak is at or
  below -1.5 dBTP in the WAV and at or below -1 dBTP in the MP4, after AAC.
- **Sound: `meta.sound.auto`.** Turns the cues derived from the picture down or off by kind: `false` for none, or
  `{ transition, text, ending }` with `true`, `false` or a gain multiplier from 0 to 1. A scene's own `cues` always play.
  Absent means as before.
- **Command: `reel sound`.** Writes `out/sound.wav` and the cue list `out/sound.json`; prints length, cue count,
  loudness and true peak.
- **Sound in render and export.** `reel render` muxes the track into the finished file with the video copied and AAC
  audio; `--no-sound` renders silent. Changing only `meta.sound` or a scene's `cues` re-mixes without redrawing a
  scene. `reel export` keeps the film's own sound, an explicit `--audio` file wins, a GIF has none.
- **Audio gate.** It now fails when `meta.sound` is on and the file has no audio track, and when audio and video differ
  by more than 0.1 s. Sound off stays skipped.
- **Output names follow the spec file.** `reel render film-desk.json` writes `out/film-desk.mp4`,
  `out/film-desk.qa-report.json` and so on, with its own scene cache, so two specs in one folder no longer overwrite
  each other. `film.json` keeps every name it had. `qa`, `export`, `stills`, `sound` and `build` follow the same rule.
  The scene cache key changed, so the first render after the upgrade draws every scene once.

## 0.1.0

First release of the plugin.

- **Engine.** A TypeScript CLI, `reel`, that Node 24 runs without a build step. It has nine commands: `doctor`,
  `init`, `scenes`, `preview`, `stills`, `render`, `qa`, `export` and `build`. Chrome and ffmpeg do the drawing
  and encoding; the plugin has no package dependencies.
- **Skills (6).** `video` (the pipeline), `release-video`, `metrics-video`, `explainer-video`, `check-film` and
  `add-scene`.
- **Agents (6).** `reel-ingest` and `reel-runner` on Haiku, `reel-builder` on Sonnet, `reel-director` and
  `reel-reviewer` on Opus, `reel-auteur` on Fable.
- **Scene types (12).** `title`, `bullets`, `changelog`, `metric`, `bar-chart`, `line-chart`, `compare`, `code`,
  `flow`, `image`, `quote` and `outro`. Each re-lays itself out at 16:9, 1:1 and 9:16.
- **Project scenes.** `.js` or `.ts` files that call `Reel.scene`, listed in `customScenes`.
- **Templates (4).** `release`, `metrics`, `explainer` and `blank`, created with `reel init`.
- **Quality gates.** Load, determinism, layout, reading holds, pacing, file properties, motion and audio, run by
  `reel qa`. `--page-only` runs the page gates in seconds without a render; `--size WxH` checks another format.
  A scene with a missing or misspelt field, a scene that throws, and text that reads `NaN` all fail.
- **Safe to stop.** A stop signal ends the browser, the encoder and the local server and removes temporary
  files. The server answers only local requests and does not serve hidden files or links out of the project.
- **Export presets (8).** `master`, `x`, `linkedin`, `youtube`, `slack`, `web`, `gif` and `webm`, with optional
  audio normalised to -14 LUFS and a poster frame.
- **Single-file build.** `reel build` bundles a film into one HTML file that plays in a browser.
- **Fonts.** Inter and JetBrains Mono, bundled under the SIL Open Font License.
