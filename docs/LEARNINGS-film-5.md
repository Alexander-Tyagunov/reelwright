# Learnings: "AI Jobs Takeover? The New WEF Report" (6:13 explainer, paper town by day), 2026-12-08 to 2026-12-09

A paper-town explainer (puppets, data cards, a river that splits shrinking from growing jobs) built in Blender 5.3 on an
M1 Pro: 101 sub-shots for the long video, 15 for a 9:16 Short, 3,020 renders, about 16 hours in the queue. Published
9 December 2026, 3:00 PM ET. The owner flagged nine moments the same evening; all nine had one family of causes.

## The owner's verdicts
| Time | Owner | Cause found |
|---|---|---|
| 0:15 | "character shadowing the scene" | Pip 7 cm from a 40 mm lens at f/9: a 68 px blur over 16 % of the frame (W01e) |
| 0:27, 0:39, 0:55, 1:33 | "sign is not fully visible" | name boards behind the flat roof's 2 mm overhang; camera below the roof line |
| 1:21, 1:26 | "unclear what should be in focus" | focus on the puppet; the card the voice reads 3-4 cm nearer, a third of a letter soft |
| 1:33 | (black blur at the left) | a shop wall 3 cm from the lens |
| 2:02 | "sign" | a tree in front of the headline card; "+8M nurses" cut by the frame |
| 2:25 | "inconsistent signs" | a data card standing over the building's own name board |

## Why review missed them
- Strips of six poses at 5 % size, judged by eye. A cut letter and a soft card do not show in a thumbnail; a near
  blur looks like "depth".
- The f-number came from a rule written for a set seen from three times farther away (blender.md rule 15).
- Nothing in the plan said which text each line of the voice is about, so focus followed the character.

## What changed (process)
1. **Lint every shot before it is queued** (`reel_blender.shot_lint.lint`): projection for frame and size, ray casts
   for anything in front, thin-lens blur for focus, a ray grid for near blobs. 1.3 s a shot; the first run on this film
   found 94 of 106 shots with errors.
2. **Focus is fitted, not chosen** (`fit_focus`): harmonic mean of the nearest and farthest subject and prominent card,
   f-number from the blur limit (f/20-f/48 here).
3. **Direct with arithmetic, then look** (film-side `jt_tools.solve`): cheat dressing out of one shot (a tree, a
   half-hidden name board), then search small orbit / dolly / raise moves of a locked camera and keep the one with the
   fewest lint errors; store the result in `plan/direction.json` so every rebuild is the same.
4. **Cuts and puppets are checked by geometry** (`continuity`, `figures`): 180-degree line by the sign of a cross
   product, screen order by projected x, jump cuts by angle and size change, sinking and interpenetration by boxes,
   strobing by screen step per pose.
5. A quick draft of every pose (not six) before the final render, as in Atlas Cloud's Claude + Blender workflow
   ("stills along the path before rendering"): the lint is the numeric form of that look.

## Numbers worth keeping
- Blur circle: c = f^2 |d - s| / (N d (s - f)). 40 mm, f/9, focus 0.17 m, card at 0.21 m: 14 px on a 1920 frame.
- Readable on a phone: a card's letters at least 22 px per 1080 of frame height, blur under 30 % of the letter height.
- Full re-render of this film: ~16 h at 48 samples (15-19 s a frame), so a lint pass of 3 minutes is cheap insurance.
