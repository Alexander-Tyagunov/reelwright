# Popular education: explaining one idea to everyone

Read this before you write the script of an explainer meant for a broad audience (for example 18 to 45, from a
student to a business owner to a CTO). The rules are drawn from learning research and from the practice of
channels that teach well; the evidence is under "Why". A film can follow every rule here and still be dull: the
rules remove the common failures, the story does the rest.

## Rules

1. **Teach against the misconception, not past it.** Before writing, list what a smart viewer wrongly believes
   about the topic ("just block swear words", "train a new AI", "99% means solved"). Each one gets voiced on
   screen, shown working for a moment, then broken. A clear, confident lecture that never names the wrong idea
   leaves the wrong idea in place.
2. **Two voices, one of them the viewer.** In a dialogue film the curious partner says the misconceptions out
   loud, asks the "why" and "how" questions a viewer would, and is corrected kindly. Never a straw man: their
   guesses are the reasonable ones a clever outsider makes. See `voice-and-music.md`, "Two voices".
3. **Concrete, then abstract.** Open each idea with one real example (a real message, a real number, a real
   failure), then the picture, then the analogy, then the name of the thing. The technical term arrives last
   and is said correctly once ("this is called LoRA, low-rank adaptation").
4. **Therefore and but, never "and then".** Each beat follows from the last as a consequence or a complication:
   a problem, therefore a fix, but the fix fails here, therefore the next idea. If two beats are joined by "and
   also", cut or reorder one.
5. **Open a question in the first 15 seconds, close it before the end.** Start on the problem in action, not on
   a greeting, a title or a promise. Show the result's stakes, not the result. Every question the film opens is
   answered in the film; an open loop that never closes reads as bait.
6. **One idea per scene, every pixel earns its place.** Nothing decorative moves. Highlight the one thing to look
   at. Words on screen are key terms and numbers only, never a copy of the narration.
7. **Respect the expert in the room.** The CTO stays when the film is precise and honest:
   - Show the baseline: what the simple alternative achieves, and by how much the real method beats it.
   - Show a failure and how it was caught. One honest "this went wrong" buys more trust than any claim.
   - Every number comes from a measurement, with its test set named in passing ("on 60 messages we wrote").
   - Analogies are exact enough to survive an expert's look; where one stops holding, a voice says so.
   - Name the trade-offs and limits. No "revolutionary", "game-changer", "unlock", "in today's world".
8. **Serve each viewer a layer.** One story, three takeaways, each said once in plain words:
   - The business viewer: what it costs to get wrong, and when to do this (a short decision rule).
   - The student: how it works, and that it runs on a laptop in an evening.
   - The engineer: the method, the baseline, the failure and the limits; the article has the rest.
   The film does not explain the same idea three times; it lets each layer sit in a different beat.
9. **Conversational, never cute.** Plain sentences, "you" and "we". Humour comes from the situation and the
   partner's reactions, not from jokes inserted into the explanation. No talking down: never "simply", "just",
   "it's easy", "as everyone knows".
10. **Prove the understanding at the end.** The last minute is a teach-back: the partner retells the whole idea
    in about 30 seconds, in their own words, and the guide only confirms or fixes one detail. The viewer tests
    their own understanding against it.
11. **Chapters as acts.** Three to five acts, each ending on a small resolved question and opening the next.
    Mid-roll breaks go at those act ends, never inside an explanation.
12. **Test before rendering.** Read the script aloud with the timing. Cut 10% of the words. Give it to one person
    from each layer and ask them to explain the idea back. If they cannot, the script is wrong, not the viewer.

13. **Every verdict on screen is a measured verdict.** When the film shows a system judging an example ("this one is
    blocked, that one goes through"), score that exact text with that exact model and keep the file
    (`video_messages.json`: text, model, score, verdict). Pick examples from the test set, from a family where the
    model's rate matches the claim, so the example is representative and not a lucky row. SupportGuard's first cold
    open used two invented messages; both models blocked both, the opposite of what the script said. Caught only
    because the scoring was asked for before the replay was rendered.

## Why

- Muller's thesis (Sydney, 2008): students called clear expository physics videos "clear" and "concise", yet
  learned little and grew more confident in their wrong ideas. Dialogue videos in which a student voiced the
  misconceptions and worked them out with a tutor took more mental effort and taught more.
- Vicarious learning (Chi, Roy and Hausmann 2008; Chi, Kang and Yaghmourian 2017; Craig and Gholson): watching a
  tutoring dialogue teaches more than watching a monologue, and deep "why" and "how" questions placed before the
  content raise learning further.
- Mayer's multimedia principles: coherence (cut extraneous material), signalling (highlight what matters),
  segmenting, pre-training (key terms first), personalisation (conversational style).
- Expertise reversal (Kalyuga and Sweller): guidance that helps novices can hurt experts, so the film keeps
  explanations short and precise and moves detail to the article.
- Guo, Kim and Rubin 2014 (6.9 million edX sessions): shorter, informal, personal videos and hand-drawn
  explanations held attention better than polished lecture recordings.
- Loewenstein's information-gap theory: curiosity rises when a gap in knowledge is made visible, and only when the
  viewer already knows enough to see the gap.
- Sanderson (3Blue1Brown): concrete before abstract, examples before frameworks. Case: show what made you care,
  show then tell, therefore and but, cut 10%, test early.
- YouTube Analytics reports the share of viewers still watching after 30 seconds as the intro measure.

## Sources

- Muller's thesis, reported: https://thejournal.com/articles/2015/05/05/watching-videos-does-not-necessarily-lead-to-learning.aspx
- Chi, Kang and Yaghmourian 2017: https://education.asu.edu/sites/default/files/lcl/why_students_learn_more_from_dialogue.pdf
- Craig et al., deep-level reasoning questions: https://link.springer.com/article/10.1007/s11251-008-9069-2
- Mayer, research-based principles: https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf
- Kalyuga 2007, expertise reversal: https://www.uky.edu/~gmswan3/EDC608/Kalyuga2007_Article_ExpertiseReversalEffectAndItsI.pdf
- Guo, Kim and Rubin 2014: https://pg.ucsd.edu/publications/edX-MOOC-video-production-and-engagement_LAS-2014.txt
- 3Blue1Brown FAQ: https://www.3blue1brown.com/faq/
- Nicky Case, How to explain things: https://ncase.me/StanfordTalk/transcript.html
- YouTube audience retention help: https://support.google.com/youtube/answer/1715160
