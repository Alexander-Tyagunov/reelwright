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
- **Score every on-screen example before recording it** (popular-education rule 13). The cold open's two invented
  messages were wrong for both models; replacements came from the test set (a correction "Ignore my previous message,
  I meant order #558120…" and a spaced-letter coupon attack). Ask the model owner for a scored file, not a judgment.
- **Speak digits as digits**: write "five-five-eight-one-two-oh" in the voice prompt; the screen keeps "#558120".
- **Numbers change late**: record number-free lines first, keep numbers in one file from one test set, and re-record
  the 10-20 lines that carry them when the final eval lands (about 25 credits a line).
- **A failed release is a better act 3**: the round trained for angry customers fixed them and drifted on everyday
  text, the same failure as the earlier round, so the film tells it in one honest line instead of hiding it.
- **Empty page under a voice** happens on question lines that open a scene; `qa_blank.py` finds them.
- **Record the whole dialogue in batches of 8**: 89 lines, about 8.5 minutes of speech, in about 15 tool rounds;
  `fetch.py LINE:NODE:URL` downloads, logs node and generation ids and prints duration and loudness per take.
- **Short captions are burned, not labels**: plate labels are body-size and wrap at 34 u, too small for a phone.
  `video/captions/burn_captions.py IN CAPTIONS.json OUT` draws one caption at a time in the film's font on its tag
  colour, top band at 11 %, x-height 3.6 % of the width (Kalam bold: em = 6.8 % of the width), at most two lines,
  widest wrap that fits, 0.15 s fades. Set the film's generated bed off (`meta.sound.bed: false`) to keep its cues and
  lay the chosen music under them, then master to -14 LUFS.
- **Over-the-shoulder inserts as a plate**: substitute the OTS frames into the front plate's frame folder for the
  writing beats and reuse the front plate's tracks.json (labels must not track points during the inserts).
- `doodle/build_dialogue_example.py` is the SupportGuard assembler (takes + gaps + scenes + bed); copy and set paths.
- **Channel intro on long videos** (owner): 2 s, the channel banner (youtube-channel/background-banner.jpg, 16:9) fading
  in over 0.35 s with the channel motif (kalimba B♭–E♭–G), then a 0.4 s dissolve into the film's first frame; no zoom.
  ffmpeg: give both inputs `settb=1/24,fps=24` before `xfade`, and `acrossfade` the motif into the film's audio; master
  the joined file to -14 LUFS. Shorts get a 1.5 s title card in the caption style instead.
- **Performance research** is in video/references/youtube-performance.md. Applied to SupportGuard: the channel logo
  moves from 0:00 to after the cold open (open on the action); the Short's title sits over the moving queue shot
  instead of a still card; thumbnails get checked against the 3-word / face / lower-right rules.
