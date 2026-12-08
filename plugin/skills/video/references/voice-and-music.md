# Voice and music with ElevenLabs

Read this before you write a narration script, choose a voice, or make a music bed for a film. The rules in
"Rules" are hard rules. The other sections give the facts behind them. Facts were checked on 2026-11-29 against
the ElevenLabs docs (Text to Speech best practices, Models, Music best practices, Music terms). Check the Models
page again when you start a film: models and limits change. To generate from the session, connect ElevenLabs
through MCP as `elevenlabs-mcp.md` says; otherwise the owner generates in the web app.

## Rules

1. **Model.** Narration uses Eleven v4 (`eleven_v4`). Do not use v4 Turbo (`eleven_v4_turbo`): it is the
   real-time variant for agents. Do not use v3 for a Voice Library voice or a professional clone: v4 is better
   for both. Use Multilingual v2 only when a v4 take fails on the same text after three tries.
2. **One narrator per series.** The voice is part of the channel brand. Record the voice name and voice ID in
   the studio profile ledger and use the same voice in every film of the series. Change it only when the owner
   asks.
3. **Choose the voice by ear, with the film's own words.** Preview candidates with one real paragraph of the
   script, not the library demo text. Pick two finalists of different gender (see "Male or female"), make the
   same 30-second paragraph with both, and let the owner choose. Do not choose the voice without the owner.
4. **Write for the ear.** On Eleven v4 and v3, numbers, prices and dates go in their normal written form
   ("14 out of 100", "3.6%"): the model reads them well, and the ElevenLabs model guide asks for it. Spell out
   only what is not normal prose: URLs, code, file names and unusual symbols. Acronyms that are said as a word
   get the IPA for it in slashes the first time it fails ("LoRA" as `/ˈlɔːrə/`). On Multilingual v2, Flash and
   Turbo, write every number as words. Keep two files: `narration.md` (what the viewer reads in captions) and
   `narration.tts.md` (what the voice reads).
5. **No SSML breaks.** v4 and v3 ignore `<break>`. Make pauses with a new paragraph, an ellipsis (…), a dash, or
   a `[short pause]` / `[long pause]` tag. For a pause longer than one second, cut the audio into scene chunks
   and put silence between them in the edit.
6. **Few tags, voice tags only.** An explainer narrator gets at most one audio tag per paragraph, and only tags
   that describe the voice: `[warm]`, `[curious]`, `[thoughtful]`, `[amused]`, `[short pause]`, `[sighs]`,
   `[chuckles]`. No sound-effect tags (`[applause]`, `[explosion]`) in narration: they make sounds. Use a
   descriptive tag when one word is ambiguous (`[low, calm voice]`, not `[low]`). Match the tag to the voice: a
   calm voice does not shout well.
7. **Emphasis with capitals, sparingly.** One CAPITALIZED word per paragraph at most. Ellipses add weight and a
   pause. Normal punctuation sets the rhythm.
8. **Generate by scene, with context.** One request per scene or per paragraph group (30 to 90 seconds). In the
   API, send `previous_text` and `next_text` (or up to three `previous_request_ids`) so the prosody joins across
   chunks; keep the same voice, model, settings and `seed` for the whole film. In the web app, generate scene by
   scene in one Studio project so the context carries.
9. **Settings.** Leave voice settings at their defaults for a new voiceover (stability 0.5). Raise stability
   toward 0.7 only when takes vary too much; lower similarity only when a take sounds strained. v4 and v3 have no
   speed setting: pace with punctuation, `[slowly]` and `[pause]`. Speed (0.7 to 1.2) exists on the older models.
10. **Takes.** Make two or three takes of each chunk and keep the best. Two free regenerations are allowed when
    the text and settings are identical. Listen for wrong words, spoken tags, wrong stress on names, and pace
    changes. A tag that the voice speaks aloud is a defect: remove it or rephrase. Measure the
    loudness of every chosen take: one more than 4 LU below the median of its speaker is probably a whisper.
    `[softly]` turned a whole line into a whisper on a library voice under v4; use punctuation for a gentle line.
11. **Pronunciation.** For a word the voice says wrong, first respell it. If that fails, write the IPA inside
    slashes in the text, with stress marks, for example `"/ˈlɔːrə/"`. Test it with the chosen voice. Wrap only
    the words that need it.
12. **Mix.** The music bed sits about 20 dB under the voices and ducks further while anyone speaks. The owner
    found a bed at 0.35 of full level too loud under dialogue and asked for half of that.
12b. **Audio format.** Download MP3 44.1 kHz 192 kbps (Creator plan and up) or WAV/PCM 44.1 kHz (Pro plan, API
    only). Loudness-normalize the final mix in the edit (YouTube target about -14 LUFS integrated, narration
    peaks below -1 dBTP).
13. **Music never audibly restarts.** Either make the bed in one generation at the exact film length, or build
    it from three generated parts: a 5 to 10 second intro, a body of about 60 seconds written as a seamless loop
    (same key, tempo and density at both ends, no ending), and a 5 second outro. Repeat the body to length (`audio/build_bed.py`) with
    a 2 to 4 second equal-power crossfade at each join, placed where the picture or the dialogue rests, then the
    outro. Check every join by ear and with a loudness plot; a step at a join is a defect. Ask for "instrumental
    only". The music source is the owner's choice: Google Lyria through the Gemini API is far cheaper per track
    than ElevenLabs Music, so keep ElevenLabs credits for voices when Lyria is set up.
14. **Music prompts answer five questions:** genre, mood, instruments, tempo (BPM) and production era. Add the
    key if a second track must match. Narrate the arrangement in order ("start with just…, then bring in…") and
    say what is banned ("no drums", "no melody"). A bed under a voice needs space: "sparse, low in the mid
    range, no lead melody, leaves room for a voiceover".
15. **Music prompts never name** an artist, songwriter, song, album, label or publisher, and never contain
    lyrics from a real song (Music terms, section 2.1). Describe the sound instead.
16. **Licence and disclosure.** The paid plans (Starter and up) include a commercial licence for speech and
    music. The Creator plan's music rights cover online commercial use, including monetized YouTube, but not
    film, TV, radio or studio games, and it is for individual use. No attribution is needed. Follow the
    platform's AI-content disclosure and labelling rules when you publish.

## Two voices in conversation

A dialogue explainer uses two voices: a guide who knows the subject and a curious partner who stands in for the
viewer. It teaches better than a monologue when the partner's questions are the ones a viewer would ask.

- **Roles.** The guide explains; the partner asks, guesses, sometimes guesses wrong, and is corrected kindly.
  Near the end the partner explains the idea back in their own words, and the guide only confirms. That
  teach-back is the proof of understanding the film promises.
- **Lines.** One or two sentences per line. The guide speaks for 25 seconds at most before the partner reacts.
  Every partner line earns its place: a question, a wrong guess, an "oh, so it's like…", or a joke that carries
  the idea. No filler agreement ("Right." "Exactly.") on its own line.
- **Contrast.** The two voices differ clearly in gender, pitch or texture, so a listener never has to guess who
  speaks. Captions use one colour per speaker.
- **Generation.** One speech request per line, each with its own voice (the MCP speech tool takes one voice).
  Tags that help the hand-over: `[jumping in]`, `[interrupting]`, `[overlapping]`, `[curious]`, `[amused]`.
  Lay the lines out in the edit with gaps of 0.15 to 0.4 seconds, a little overlap for an interruption, and a
  longer gap only where a picture needs time.
- **Numbers and claims** come only from the film's measured results; the dialogue does not round them up.

## Male or female

There is no universal answer; there is a measured default. In the CXL Institute study (202 US adults, one
explainer video, four voices), viewers rated the female voices as significantly more trustworthy, and the
professional female voice was the clear favourite; the professional male voice was rated least appealing.
Professional versus amateur had no significant effect on trust. Limits: four voices only, one video, the
respondents' gender was not recorded, and accents were not tested. Other surveys report a split: male voices
are heard as more forceful, female voices as more soothing.

Default for this channel's explainers: a warm, calm, conversational female voice in a mid to low register,
documentary pace. Always test it against one male finalist with the same paragraph (rule 3), because the
channel's own audience is likely mostly male and only the owner's ear decides. Avoid "announcer" and
"trailer" voices of either gender: they read as advertising.

What makes a narrator good matters more than gender: clear consonants, a natural pace of about 140 to 160
words per minute, small pitch movement, no sales energy, and a voice whose library sample already contains the
delivery you need (calm narration). A delivery that is in the voice's training data is easier to reproduce than
one that a tag asks for.

## Facts

- Eleven v4: up to 100,000 characters per request, 90+ languages, audio tags, IPA in slashes, keeps the
  speaker stable over long text. v3: 5,000 characters; Multilingual v2: 10,000; Flash v2.5: 40,000.
- Text normalization is on by default. Numbers, money, dates, times, phone numbers, addresses, URLs, units and
  shortcuts are still the usual errors. Normalize in the script (rule 4).
- Emotion comes from context or explicit tags; tags are more predictable. Narrative stage directions in the
  text ("she said sadly") are spoken aloud and must be cut later.
- Pacing depends on the voice sample; speed is a voice setting (0.7 to 1.2, default 1.0).
- Pronunciation dictionaries (.pls or .txt, alias or phoneme rules, case sensitive, first match wins) work in
  Studio, Dubbing Studio and the API, up to three per request. They help a series with fixed names.
- The "Enhance" button in the web app adds tags with an LLM. Its rules match ours: never change the words,
  only voice tags, no tags for music or actions. Review what it adds; for an explainer it usually adds too many.
- Music v2.5 (`music_v2_5`) is the current music model: BPM and key are followed closely, studio words
  ("bone-dry", "plate reverb", "tape saturation") change the mix, "instrumental only" removes vocals, timing
  cues ("instrumental only after 1:45") and composition plans control sections. An audio reference of about 30
  seconds of your own music sets the feel.

## Choosing music for an explainer

The evidence on music under instruction is mixed, so music in a teaching film earns its place by mood and
pacing, and must cost the viewer nothing in understanding.

1. **Instrumental only, always.** Music with lyrics measurably hurts memory and reading comprehension;
   instrumental music showed no credible harm in the same study. Lyria and ElevenLabs both add vocals unless told
   not to: say "instrumental only, no vocals, no choir, no humming", and check every take.
2. **Positive and moderately energetic.** Major mode lifts mood, tempo sets arousal; moderate arousal and a
   positive mood help thinking, very high or very low arousal hurts it. Default: major key, 90 to 110 BPM, steady,
   no build-ups. Sad or tense colour only for a beat that needs it, never as the bed.
3. **At least 20 dB under the voices while anyone speaks** (the WCAG level for background audio), ducked by a
   sidechain on the dialogue. Rise to about 10 to 12 dB under in picture-only holds and act breaks. Measure the
   voice-over-music ratio on the mix; a median under 20 dB while speaking is a defect.
4. **Keep the speech band clear.** Lower-mid instruments (acoustic guitar, middle piano, tenor sax) mask a male
   voice; upper ones (flute, solo violin, alto sax) mask a female voice. Prefer a low layer (bass, pad) and a high
   layer (bells, plucks) with an empty middle, then cut about 4 dB around 2.2 kHz on the music. Prompts do not
   reliably control register, so measure: the share of music energy in 300 to 3,400 Hz. Below about 20% is good;
   two takes asked for an "empty middle" came back at 15% and 45%.
5. **Quieter, or absent, under the hardest idea.** Music helped least and harmed most on an easier instructional
   video in one study; it also lowers how demanding viewers think the content is. Drop the bed further, or out,
   under the densest explanation beat (for example the LoRA beat) and bring it back at the next picture hold.
6. **One palette per film, one motif per channel.** Professional explainers give each film its own score for
   mood. Keep one instrument palette and key across a film's acts; vary only density. A short recurring motif (a
   few notes on one instrument) at the open, act breaks and end becomes the channel's sound.

## Music with Google Lyria

- Endpoint: `POST https://generativelanguage.googleapis.com/v1beta/interactions` with header `x-goog-api-key`
  and body `{"model": "lyria-3.5", "input": "<prompt>"}`. The audio comes back base64-encoded in the response
  (MP3, 44.1 kHz stereo, by default). `lyria-3-clip-preview` makes fixed 30-second clips.
- Length, tempo, key and "instrumental only, no vocals" go in the prompt; there are no parameters for them.
  Asking for "about 2 minutes 15 seconds" gave 130 to 136 seconds.
- Price: $0.08 a song on the paid API tier, no free tier. All output carries an inaudible SynthID watermark.
  Prompts naming an artist or asking for copyrighted lyrics are blocked.
- Setup: the session's network allowlist needs `generativelanguage.googleapis.com`. The owner keeps the key in a
  git-ignored `.env` on their own computer; the session reads it there, never prints it, and calls the API from
  that computer. Check that `.env` is ignored before reading it.
- Generated tracks land in a git-ignored folder; never commit generated music.

## Example: one narration paragraph, ready for the voice

```
[warm] Imagine a support chat that turns away fourteen out of every hundred real customers… just because they are angry.

[thoughtful] That is what an off-the-shelf guard did on our test. After one evening of training on a laptop, it turned away four.
```

## Example: a bed under a ten-minute explainer, first act

```
Calm documentary underscore, instrumental only, 84 BPM, in D major. Felt piano and soft nylon guitar, warm
analog tape, close-mic'd, dry room. Start with just sparse piano, bring in a low string pad after thirty
seconds. No drums, no lead melody, low in the mid range, leaves room for a voiceover. 3 minutes 30 seconds.
```

## Captions show digits
The narration spells numbers out for the voice ("fifteen hundred", "twenty thirty-two"); the captions should show
digits ("1,500", "2032") so they read at a glance and match the numbers on screen. Convert with a table of the
script's spoken numbers before cutting captions into chunks (`docs/LEARNINGS-film-5.md`).
