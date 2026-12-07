
## Proven before it ships (owner rule, 2026-11-29)
A feature, tool, rule or style enters the plugin only with its proof in the same commit:
- code: a test in `tests/unit` (TypeScript) or `tests/python` (Python tools: `npm run test:python`) that builds its own
  synthetic input and checks the behaviour that matters (length, position, timing, that it refuses bad input);
- a look or a style (doodles, captions, staging): a rendered proof image or clip from a real film and the owner's
  verdict, recorded in the skill's references or LEARNINGS;
- a best practice: its source (study, measurement or owner decision) beside it.
Experimental work stays in the film's own folder until it has its proof.
