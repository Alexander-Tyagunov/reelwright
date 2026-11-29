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
4. **Write for the ear, then normalize.** The script that goes to the voice contains no digits, symbols,
   abbreviations, URLs or code. Write every number as words, in the form a person says it ("fourteen out of a
   hundred", "three point six percent"). Write acronyms the way they are said ("LoRA" as "Laura", "API" as
   "A P I"). Keep two files: `narration.md` (what the viewer reads in captions) and `narration.tts.md` (what the
   voice reads).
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
9. **Settings.** Start at Stability "Natural" (the 50% mark), Similarity 75%, Speed 1.0. Move to "Creative" only
   for a scene that needs more emotion, and to "Robust" when takes vary too much. Speed stays in 0.95 to 1.05 for
   narration; the allowed range is 0.7 to 1.2 and the ends lose quality.
10. **Takes.** Make two or three takes of each chunk and keep the best. Two free regenerations are allowed when
    the text and settings are identical. Listen for wrong words, spoken tags, wrong stress on names, and pace
    changes. A tag that the voice speaks aloud is a defect: remove it or rephrase.
11. **Pronunciation.** For a word the voice says wrong, first respell it. If that fails, write the IPA inside
    slashes in the text, with stress marks, for example `"/ˈlɔːrə/"`. Test it with the chosen voice. Wrap only
    the words that need it.
12. **Audio format.** Download MP3 44.1 kHz 192 kbps (Creator plan and up) or WAV/PCM 44.1 kHz (Pro plan, API
    only). Loudness-normalize the final mix in the edit (YouTube target about -14 LUFS integrated, narration
    peaks below -1 dBTP).
13. **Music is one continuous bed.** Make the bed in one generation of the exact film length (3 s to 5 min per
    track). Never loop or restart a short track under a longer film: the restart is audible. Ask for
    "instrumental only". For a film over 5 minutes, make one track per act and crossfade at an act break.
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
