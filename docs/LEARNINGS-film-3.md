# Learnings: SupportGuard v2 (Short restage + 10-minute dialogue explainer), 2026-11-29

## The owner's verdicts that became rules
- **Staging truth** (handmade.md check 10, critic rubric): props turned to the lens instead of the character read as
  staged AI. Papers face the character; the audience reads them over the shoulder or not at all.
- **Two voices teach better than one** (voice-and-music.md, "Two voices"; popular-education.md): a guide and a curious
  partner who voices the misconceptions, ending with a teach-back.
- **Music**: cheerful, major key, moderate tempo, at least 20 dB under the voices, never an audible restart; ambient
  beds are built as intro + seamless one-minute loop + outro (`video/audio/build_bed.py`, waveform-aligned 3 s
  equal-power joins measured level within 1 dB). Lyria for music, ElevenLabs credits for voices.
- **Doodles** for long explainers (references/doodle.md, `video/doodle/reel_doodle.py`): approved on a 10-second sample.

## Process
- **Sample before building, every time.** A 10 s doodle sample and a 30 s dialogue test each saved a wrong build.
- **Preview strips first** (`film.strip`, 6 poses ≈ 30-50 s) and iterate the camera and staging on them; six strips
  took shot S from "AI look" to natural before the final render.
- **A running render cannot be cancelled by the queue** (`cancel` only removes queued jobs): kill the job's Blender
  pid from Blender's Python, then write the job state `cancelled`. Kill a wrong render early.
- **Contention**: a training or eval run on the same Mac doubles seconds per pose (17 → 35-40 s). Plan renders around
  it or accept the slower time.
- **Desktop ↔ Code channel**: two sessions on one project coordinate through one markdown file (tasks with owners,
  an append-only log, a "For the owner" section), each reading it every 10 minutes (Code: `sleep 540`; Desktop: a
  self-rescheduling 10-minute check). CLAUDE.md tells Code to read it first.
- **ElevenLabs via MCP**: one request per line; each call's result is about 1.5 KB of context, so record in batches and
  keep node and generation ids in a file; download with `creative_get_generations` (4 ids a call). The flow sandbox
  failed to prepare inputs for a 16-file zip; do not rely on it for bulk download.
- **`[softly]` makes a whisper** on library voices under v4; check every take's loudness against its speaker's median.
