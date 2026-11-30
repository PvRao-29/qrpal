# Adding topics and problems

Every problem is a folder. The app discovers it automatically; there is no registry to edit.

```
problems/
  <topic-slug>/
    topic.json              # name, order, tagline, notes ("what to know cold"), refs
    lesson.md               # the topic taught from zero, with a reading plan
    drills.json             # rapid-fire concept cards for spaced repetition
    <problem-slug>/
      problem.md            # frontmatter + statement (Markdown + math)
      starter.py            # what the candidate sees first
      solution.py           # reference solution (used to generate expected outputs)
      tests.py              # test INPUTS, pinned known answers (+ optional scale() for the Complexity view)
      notes.md              # concept notes: idea, derivation, usual mistakes, follow-ups (hidden until solved/revealed)
```

## What a QRPal problem is
A conceptual question with a checkable general answer. The candidate should have to **derive** something (a formula,
a recursion, an estimator, a procedure), then implement it as a function of the parameters. Hidden tests use
parameters the candidate hasn't seen, so quoting the famous number doesn't pass.

Good shapes:
- **Closed form or exact recursion**: "expected rolls until k sixes in a row, for success probability p".
- **Exact computation where no closed form exists**: an optimal-stopping value by backward induction, an absorption
  probability by solving the linear system.
- **Estimators and procedures on data**: OLS by the normal equations, a ridge path, an EWMA, max drawdown,
  walk-forward splits. Inputs are small lists; the reference is deterministic.
- **"What happens if" experiments made numeric**: the slope after you duplicate every row, the standard error after
  you add a collinear column, the Sharpe ratio after you change the sampling frequency.

Avoid: pure trivia, anything answered by a single constant with no parameters, anything that needs numpy, and
simulation-only answers (noisy to grade; if a simulation is the point, seed it and use a loose `rtol`).

## topic.json
```json
{
  "name": "Regression",
  "order": 5,
  "tagline": "One line on what the topic covers and why interviewers care.",
  "notes": "Markdown (math allowed): the handful of facts to know cold for this topic.",
  "refs": ["Zhou, A Practical Guide to Quantitative Finance Interviews, ch. 3.6", {"title": "A linked reference", "url": "https://..."}]
}
```

## lesson.md
The topic taught from zero, shown when the learner opens a topic's **Lesson**. Markdown + math, 800–1,400 words,
written for someone who has seen the material once and forgotten half of it. Use these `##` headings:

```markdown
## Why this matters        what a quant researcher uses this for; two or three sentences
## From zero               definitions and core results, each with the intuition and a tiny worked example
## The moves               the problem-solving patterns, as a numbered list
## Worked example          one problem solved end to end
## Common traps            the mistakes people make
## Reading plan            which sections of the reading list to read, in order (only cite what you have checked)
```
The lesson explains; it never gives away the answer to one of the topic's problems.

## drills.json
Concept cards for the **Drills** mode (self-graded, spaced repetition). A JSON list of
```json
{"id": "double-six", "level": 2, "q": "question (Markdown + math)", "a": "answer (Markdown + math)", "tags": ["patterns"]}
```
- `level` 1 = definitions and ground-zero facts, 2 = standard results you should derive on demand, 3 = traps,
  "what happens if" and connections between ideas. Aim for about 24 cards per topic, 8 per level.
- A card is answerable in the head in under a minute: a definition, a one-line derivation, a number with its
  reason. Answers give the result **and the reason** in one to three sentences.
- `id` is unique within the topic and must not change once people have started drilling (progress is keyed on it).
- `tags` reuse the tags of the topic's problems, so the "Your gaps" view can group problems and cards together.
- In JSON every backslash is doubled: write `\\( p \\)` for inline math.

## Difficulty tiers
`difficulty` is also the tier on the learning path: **Easy** = foundations (one idea, from the lesson, 5–10
minutes), **Medium** = core (the standard derivations, 15–25 minutes), **Hard** = challenge (several ideas
combined, a non-obvious state or reduction, or a full procedure on data; 30–60 minutes). Every topic should have
all three, with at least two Easy problems that someone starting from zero can do right after the lesson.

## problem.md
```markdown
---
title: Waiting for a Streak
difficulty: Medium            # Easy | Medium | Hard
order: 1                      # sort order within the topic (easier first)
minutes: 20                   # suggested time (sets the countdown)
timeout: 20                   # seconds for a whole test run (default 20)
tags: markov chain, first-step analysis
refs: Conroy, A Collection of Dice Problems, problem 2; Zhou, ch. 5.1
---
Statement in Markdown. State the exact function/class signature in a code block, give at least one worked
example with numbers, list constraints and the tolerance, and spell out every convention (sample vs population
variance, annualisation, with/without replacement, ties, empty input, what to return when undefined).
Multi-part questions: use "### Follow-up" headings and tag the tests the same way.
End with "### What the interviewer is probing".
```

**Math:** `\( inline \)` and `$$ display $$`, rendered by KaTeX. A single `$` is always a dollar sign, so prices can
be written normally. Math inside backticks or code fences is left alone.

**refs** is optional free text shown as "Read more". Only cite a chapter, section or problem number you have checked.

## starter.py
Signatures only, with a one-line docstring and `pass` bodies. Keep every function/class the tests call.

## solution.py
A clean reference solution. The module docstring gives the derivation in a few lines and the time/space complexity.
**Expected outputs are generated by running this file**, so it must be correct and deterministic (seed any
randomness). Standard library only.

Cross-check it before you trust it: enumerate small cases exactly (`fractions.Fraction` helps), compare against a
different method, or run a seeded simulation with a few million trials. Keep the check out of the repo; keep its
conclusions in the tests as pinned values.

## tests.py
```python
import random
from engine.spec import fn, cls

T = {"rtol": 1e-9}                 # tolerance for this problem's answers

def tests():
    rng = random.Random(1)          # always seed randomness
    return [
        fn("Two sixes in a row", "expected_trials", 1 / 6, 2, expected=42.0, **T),   # pinned textbook value
        fn("Biased coin", "expected_trials", 0.7, 4, **T),                           # recorded from the reference
        fn("Random p and k", "expected_trials", round(rng.random(), 3), 9, hidden=True, **T),
        cls("Streaming", "RunningStats", [], [["add", [1.5]], ["variance", []]], float=True),
        fn("Follow-up case", "expected_rolls_any_face", 6, 2, tag="Follow-up", **T),
    ]

def scale(n):                       # optional, enables the Complexity button (only when input size matters)
    return fn(f"n={n}", "max_drawdown", [0.001] * n)

SCALE = {"sizes": [1000, 2000, 4000, 8000, 16000, 32000], "label": "n = len(returns)", "per_op": False}
```
Options:
- `tag=` ("Part 1" default, "Follow-up", "Part 2", "Stretch" = Submit-only), `hidden=True` (input hidden, Submit-only)
- `float=True`: numbers, also inside lists and dicts, match within 1e-6 relative or absolute
- `rtol=` / `atol=`: explicit tolerances. Use `rtol=1e-9` for exact formulas and small probabilities, a loose `rtol`
  for seeded simulations. A missing one defaults to rtol 1e-6 / atol 1e-12.
- `compare="unordered"`: top-level list order doesn't matter
- `expected=`: give the answer yourself instead of recording it from the reference. **Pin every value you know
  independently** (textbook numbers, hand-computed small cases, limiting cases): validation fails if the reference
  disagrees with a pinned value, which is the main protection against a wrong derivation.

Arguments and return values must be JSON-compatible (lists, dicts with string keys, numbers, strings, bools, None).
Tuples come back as lists and sets as sorted lists. Pass probabilities like `1 / 6` as floats.

## notes.md
The concept notes shown in the app's **Notes** tab (hidden until the problem is solved or the candidate clicks
Reveal). Use these headings:

```markdown
### The idea            one paragraph: what makes the problem tractable
### Derivation          the actual steps, with the final formula
### Sanity checks       limiting cases, a number to remember, why the answer has the size it has
### Usual mistakes      what candidates get wrong
### Follow-ups an interviewer asks next     with one-line answers
```

## Validate
```bash
python3 tools/validate.py <topic>             # or <topic>/<problem>, or nothing for all
python3 tools/readme.py                       # regenerate the README topic table
```
Validation generates expected outputs, checks the reference passes (including every pinned value), that float
answers carry a tolerance, that there are hidden tests, that the starter compiles and that the benchmark runs. It
also checks each topic's `drills.json` and reports whether it has a lesson.

## Quality bar
- Write problems in your own words. Books and notes tell you which ideas matter; don't paste their text.
- Don't claim a problem was asked at a particular firm unless you have a report that says so.
- General parameters, not one constant. 8+ tests: visible examples and edge cases (p = 0 or 1, n = 1, degenerate
  data), at least two pinned values, and seeded hidden parameter sets.
- Follow-ups as separately tagged tests, so people can pass Part 1 first.
- Notes for every problem; a lesson and drills for every topic.

## Removing a topic
```bash
git rm -r problems/<topic> && rm -f .cache/<topic>__*
python3 tools/readme.py
```
