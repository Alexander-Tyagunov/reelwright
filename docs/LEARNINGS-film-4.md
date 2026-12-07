# Learnings: "Why AI can't spell strawberry" (5:24 explainer + a supporting Short), 2026-12-04 to 2026-12-07

The first long-form video of the channel's growth plan, built in one unattended night on an M1 Pro (Blender 5.3,
Cycles), then a second Short after the owner rejected the first. Published 5 December 2026; the Short scheduled
for 6 December.

## The owner's verdicts that became rules
- **A supporting Short is its own story** (youtube-performance.md, rules 13 to 17; publish SKILL.md). The first Short
  was 42 s cut from the long video: "weird, ends nowhere, sums up nothing, no selling thumbnail". The second was
  written for the Short: 14 lines, 80 s, one obstacle (the AI says 2) and its solution (spell it out, 1-2-3), a
  payoff line ("It just never saw the letters"), and an ending that asks the opening question over a last frame that
  matches the first, so it loops. Its own 9:16 cover, Related video set to the long video, one-line description with
  three hashtags.
- **American narration for a US audience.** Two library voices (an explainer and an asker), not a clone of the
  owner's voice; the first British pair was recorded and replaced.
- **Spend on voices, not on generated pictures.** Every picture is Blender; ElevenLabs is used for voices and one
  music track only.
- **Promote organically, not with ads** (youtube-performance.md, rules 18 and 19).

## What made a 5-minute film fit in one night
- **Voice first** (`reel_blender.voice_timing`). Lines were recorded, trimmed and loudness-matched (-18 LUFS) before
  any shot existed; silencedetect gave the pauses inside each line; the layout gave every shot a length in whole
  poses and every event a pose (`at`, `word`, `end`). Speeding all lines by 7 % (atempo 1.07) brought the Short
  from 85 to 80 s without sounding rushed.
- **Render only the poses that change** (`reel_blender.holds`). 3,893 poses became 725 renders for the long video,
  328 for the 80 s Short; about 9 to 10 s a frame at 48 samples.
- **Exact frame counts.** The first assembly of the long video was 0.7 s longer than its sound: each of the 20 shot
  windows had gained one frame. `-frames:v` with the exact count fixed it (324.507 s against 324.5 planned; the
  Short 79.854 s against 79.833).
- **One sequence timeline per set.** Shots on one set (B1 to B3) bake windows of one timeline (`seq_off`), so props
  carry across cuts.

## Layout in 9:16 (the Short)
- The story plays in the upper two thirds; captions sit at about 66 % of the height (ASS, bottom-aligned, MarginV
  610 of 1920) and the Shorts interface covers the bottom fifth and the right edge.
- Camera 0.54 m above the mat at 40 mm gives a frame 0.27 m wide; the first try at 0.60 m left every prop too small
  on a phone. Handwritten notes under 13 mm type could not be read in the preview strips; counting numbers needed
  30 mm.
- Preview strips of 4 to 6 poses per shot caught every layout fault (notes off the frame edge, tags overlapping,
  letters still flying at a cut) before the 50-minute render.

## Publishing (checked in YouTube Studio, 5 to 7 December 2026)
- The upload form's **AI use** question now lists four specific cases; a paper explainer with library voices and
  background AI music meets none of them, so it was answered "No" (upload-checklist.md has the reasoning).
- Title and thumbnail **A/B testing** takes up to three pairs; the test starts when the video is public.
- A Short's **Related video** is under Video elements, not Details; its cover uploads under Thumbnail on a computer.
- Captions (SRT) upload with timing under Video elements, Subtitles, Upload file, "With timing".

## Process
- **Pushing from the Mac's sandbox is blocked** (only clone, fetch and downloads reach GitHub from it). Commits are
  made there and the owner pushes from his own terminal.
- Browser uploads of large files cannot go through the browser tool (3.8 MB limit): the owner picks the video file;
  thumbnails, captions and every field can be filled for him.
- Nobody watched either film at speed with sound before the owner did; that remains the owner's step.

## Numbers
| | Long video | Short v2 |
|---|---|---|
| Length | 5:24 | 1:20 |
| Lines, voices | 36, two | 14, two |
| Poses / rendered frames | 3,893 / 725 | 958 / 328 |
| ElevenLabs credits | about 8,200 voice (two passes) + 4,949 music | about 990 |
