# Learnings: "What happens when you press Enter on ChatGPT" (7:21 explainer + a 62 s Short), 2026-12-08

The second long video of the channel's growth plan, and the first one written against viewers' comments on the
previous one. Built in one day on the M1 Pro (Blender 5.3, Cycles, 48 samples), scheduled for 10 December (the
Short for 11 December).

## Comments on the last video became script rules
The strawberry video's two main criticisms were "outdated, mine counts 3 now" and "AI slop" about the voices. The
script answered both instead of arguing with them in the replies (the owner writes replies; Claude does not):
- **Say the critics are right, in the video, early.** Line 5 (0:32): "a lot of you told us your chatbot now counts the
  R's in strawberry just fine. You're right. And by the end of this video, you'll see exactly why." The why
  (reasoning models spell the word out) is a chapter of the new video, and the description links its timestamp.
- **The premise has to be true today.** Every claim is about how a current model works, with real numbers from an
  open model whose card is public (gpt-oss-120b: 36 layers, 128 experts with 4 used per token, 117B parameters with
  5.1B active, a 201,088-token vocabulary; token ids checked with the o200k tokenizer). Illustrative numbers (the score
  bars) are called illustrative in the description.
- **Payoff in the first 15 seconds, no channel ident up front.** The question and its one-line answer ("It didn't
  look anything up. It played one guessing game, over and over") are both out by 0:21; the channel name appears only
  on the end card.
- **An honest how-it's-made line.** The description says what is AI (script help, voices) and what is Blender, in
  place of last time's "made by hand (virtually)", which read as hiding it.
- **More natural dialogue.** The asker interrupts with short real questions ("Wait. The whole conversation? Every
  time I send something?"), the explainer answers in one breath. Gaps: 0.22 s between speakers, 0.3 s for the same
  speaker, 0.4 s at a cut, 0.9 s at the end of a chapter. The long film was not sped up (the Short of the last film
  was, by 7 %).

## Building it
- **One set per shot.** Each of the 27 shots is its own small set with `seq_off` 0; continuity comes from shared
  builder helpers that put the same thing in the same place (the chat window, the script page, the token row), not
  from one long sequence timeline. Shots can then be rebuilt and re-rendered one at a time.
- **New props, all from card, text and boxes:** a keycap you can press (a base and a cap that dips 3 mm for two
  poses), a chat window, a stack of 36 layers, a cabinet of 128 drawers with 4 lit, a die with a word on each face,
  a dial, a GPU chip, a spiral notebook, books, a seesaw cut-out that rocks in yaw. Candidates for `reel_blender`
  (ROADMAP).
- **A word die.** Faces (+z, +y, -z, -y, +x, -x) are reached by tilting k * pi/2 about x; land every roll on a yaw
  that is a whole number of turns, or the top word reads sideways. A custom text size applies to the top face only;
  on all faces it spills over the edges in a close thumbnail.
- **Loose lettering must sit above the paper it is on.** Labels at z 0 were inside the 0.6 mm card of the chat
  window and did not render; the label default is now 1.3 mm.
- **Handwriting reads small.** The hand font at the same size looks about a third smaller than the round font:
  scale it by 1.35 and never go under 12.5 mm at a 0.46 m camera (a 1080p frame about 0.41 m wide). Six of the first
  preview strips had unreadable pencil notes.
- **Pencil marks are props too.** A red cross drawn over a strip stays on the mat when the strip leaves unless it is
  hidden at the same pose.
- **Vertical framing for the Short:** camera 0.46 m up, aiming 5 cm above the middle of the story: the story fills
  the top 55 % of the frame, captions (MarginV 640 of 1920) sit just below it and the Shorts interface covers the
  rest. The first try (0.54 m, the strawberry Short's camera) left the props small at the top.
- **Thumbnails at 0.30 m**, one strip of 2 to 3 big words across about 75 % of the width, two big props under it.
- **Previews in contact sheets.** Four 6-frame strips pasted into one image per look kept the 34 shots at nine looks.
- **Cost.** 5,294 + 745 poses became 980 renders (18 %), about 2.6 hours at 9 to 10 s a frame. 61 voice lines in
  one take each; download links come from `creative_get_generations`, four ids per call.

## Sound
- A 330 s music track looped under a 441 s film with a 3 s crossfade; -24 dB under speech and -15 dB in the gaps for
  the long film (the Short keeps -21 / -12), loudness -14 LUFS.
- Caption chunks of at most 42 characters for the long film (an SRT for upload) and 30 for the Short (burnt in);
  a chunk under 12 characters is merged into the one before, so no "seconds?" alone on screen.

## The same day: a report explainer and three Shorts (WEF Future of Jobs Report 2027)
The owner asked for a second film from a published report while the first one rendered. Built in the same session:
a 6:13 main video and three 45 to 50 s Shorts, 70 voice lines (about 7,000 credits).
- **A report film starts with the report's limits.** Line 7 says the numbers are large employers' expectations for
  five years, "not a prophecy", and that small firms are not in it; the description repeats it under the numbers.
- **One idea per Short, each a loop, each from a different part of the report:** the shrinking list (coders are on
  it), 100 workers (1 in 7 get no training), the number one skill. Each Short is one continuous shot (one builder,
  one camera) that ends in its opening layout: the question mark comes back, the coloured workers lift off, the
  podium hides its card again.
- **People as data.** A 10 x 10 grid of paper workers, recoloured by laying coloured workers over the plain ones,
  carries "64 of 100 need training; 31, 19, 14" better than any bar.
- **One render queue for two films.** `film.submit` queues into the registered film's own folder, and a second film's
  runner would render at the same time as the first. `renderqueue.submit` into the first film's queue folder makes
  one runner render both films in turn (`films/jobs/scripts/jb_tools.submit_shared`).
- **Digits in captions.** The voice reads "fifteen hundred" and "twenty thirty-two"; captions now show "1,500" and
  "2032" (a spoken-number table applied before chunking), which reads faster and matches the cards on screen.
- **ffmpeg can hang** on `silenceremove,areverse,silenceremove,loudnorm` for one file in seventy. Trimming in numpy
  (the first and last 10 ms window above -45 dB, plus 50 / 80 ms) and running only loudnorm in ffmpeg, with
  `-nostdin` and a timeout on every call, never hung.
- **Annotation lettering:** a handwritten note longer than about 16 characters does not fit the frame at a readable
  size; set it in the rounded sans at 13 mm instead, and keep handwriting for one to three words.
