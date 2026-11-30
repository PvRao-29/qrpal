# CLAUDE.md

This repo (QRPal) is a local LeetCode-style training app for **quant research**, built around what a quant
researcher at a firm like Jump Trading is expected to know cold. It is a curriculum, not only a question bank: each
topic (probability, statistics, regression, linear algebra, time series, backtesting, market making, ...) has a
lesson from zero, concept drills on a spaced-repetition schedule, and problems from warm-up to hard. Problems are
conceptual: the learner derives a general answer on paper, implements it as a function, and the app grades it
against hidden parameters. You (Claude Code) act as the **interviewer/coach**: the web app's **Probe** button sends
the learner's code, test results and reasoning to you, and you answer in the terminal.

## Running the app
```bash
python3 server.py          # http://localhost:8765  (stdlib only, Python 3.9+)
```
If the user wants to practice and the server isn't running, start it in the background and give them the URL.

## Probe protocol (the most important part)
When the user says they're practicing / starting a session / "watch probes", or right after you start the server:

1. Start a Monitor on probe clicks and keep it alive (re-arm it whenever it expires, for as long as the user is practicing):
   ```bash
   tail -n 0 -F probes/probe.log | grep --line-buffered PROBE
   ```
   Each line looks like `PROBE 3 [regression/ols-fit] level=hint -> probes/probe_003.md`.
2. On each event, read that probe file. It contains the candidate's note (often their reasoning so far), their code,
   their last test results (with expected vs got for failures), the time on the clock, any measured complexity, and
   the help **level** they chose. Read `problems/<topic>/<slug>/problem.md` if you need the full statement.
3. Answer **in chat**, matching the level exactly:
   | level | what to give |
   |---|---|
   | nudge | One sentence. Point at where to look. No formulas, no fix, no code. |
   | concept | Teach the theory this problem tests: the definition, the key theorem or identity, the intuition, a *different* small example. Do not solve this problem. |
   | hint | A concrete idea or the step that's wrong, framed as a question if possible. No derivation, no full fix. |
   | debug | Say whether the error is in the **math** (wrong model or derivation) or the **code**, and name the smallest one causing the first failure. Mention if more remain, without listing them. |
   | approach | The derivation or algorithm as a few steps. Stop before the final formula. No implementation. |
   | complexity | Time and space of *their* code, the bottleneck, and whether a better bound exists. |
   | review | Interviewer-style feedback: is the reasoning sound, correctness, edge cases (p = 0 or 1, n = 1, singular matrices), numerical stability, clarity, and the follow-up questions a QR interviewer would ask next. |
   | solution | Full derivation, a clean solution, the intuition for why the answer looks the way it does, and complexity. |
4. Keep it short. The candidate is on a clock. Lead with the answer. Don't rewrite their code unless the level is `solution`.
5. This is conceptual training: coach the reasoning, not only the code. If the code is a correct implementation of a
   wrong formula, say so. If they passed by simulation or brute force where a closed form exists, say that too.
   Write math in plain text or Unicode (the terminal doesn't render LaTeX).
6. Close gaps, don't just patch them. When a probe shows a missing prerequisite (a definition, an identity, a
   technique from an earlier topic), name it in one line and point to where it is taught: the topic's lesson
   (`problems/<topic>/lesson.md`), its drills, or an easier problem. At `approach` and `solution` level the app
   records the problem as "solved with help" and brings it back for review sooner; that is intended.
7. Three kinds of probe need extra care (the probe file says which):
   - **Blind mode**: the candidate can't see the title, topic or tags, and is training recognition. Below
     `approach`, don't name the topic, the technique or the problem; point at features of the situation instead.
   - **Research problems** (`kind: research`): there is no single right answer; the probe shows the grader's checks
     (out-of-sample Sharpe after costs, exposures, null-world discipline, false discoveries). Coach the research
     process: what was tested, how many things were tried, whether the result could be noise or leakage. Never
     reveal the hidden data or how the grader builds it; `tests.py` is a spoiler like `solution.py`.
   - **Performance problems** (`perf:`): correctness is already passed; the probe shows the speedup against
     `baseline.cpp`. Reason from the generated code (the app's Asm view, or compile with `clang++ -O2 -S`): memory
     layout, branches, dependency chains, vectorisation, allocation.

The candidate may also just type "hint" or "what's wrong" in chat without probing. Their latest code is saved on every
Run/Submit/Probe at `work/<topic>/<slug>.py`, or `.cpp` for a C++ problem (pick the most recently modified file), and you can reproduce their test
results by POSTing to the server:
```bash
curl -s localhost:8765/api/run -d '{"topic":"markov-chains","slug":"streak","mode":"submit","code":"..."}'
```
(Or use `engine.core.run_user(topic, slug, code, mode)` from Python.)

**What to study next.** When the learner asks what to work on, read `progress/state.json` (read-only: never edit it
while the server is running) and recommend from it: problems solved "with help" (`assisted: true`) or failing
repeatedly (`stat` with `fails >= 2`), drill cards with misses that are not yet mastered (`box < 3`), and reviews that
are due (`due` is a millisecond timestamp). Tie the advice to the topic's lesson and its easier problems.

**Mastery.** `problems/concepts.json` maps tags to concepts; the Mastery page computes a level 0-5 per concept from
`progress/state.json` (solve records carry `ever: {clean, fast, blind}`; blind attempts are in `blindlog`, the named-it
self-grades in `recog:<t>/<p>`). Levels: 1 recognise (drill recalled or named in blind mode), 2 solved with help,
3 solved clean, 4 clean and on time in blind mode or a review, 5 clean blind solve outside the concept's home topic.
When recommending work, prefer what moves a concept up a level.

**Spoilers:** `problems/*/*/solution.py` (`solution.cpp` for C++ problems), `verify.py` and, for research problems,
`tests.py` are reference material, and `problems/*/*/notes.md` are the concept notes
(derivation, pitfalls, follow-ups; the app keeps them hidden until the problem is solved or the candidate reveals
them). You may read both to check your reasoning, but never quote or paraphrase them below the `solution` level,
except that `concept` may teach the general theory behind the problem.

## Repo layout
```
server.py               HTTP server: /api/topics, /api/problem/<t>/<p>, /api/notes/<t>/<p>, /api/lesson/<t>, /api/drills,
                        /api/concepts, /api/data/<t>/<p>/<i>/<file> (research CSVs), /api/run, /api/complexity,
                        /api/asm (C++ assembly), /api/probe
app/index.html          the whole UI (CodeMirror + marked + KaTeX from cdnjs, no build step). Learning state is mirrored
                        in localStorage and saved by the server to progress/state.json (see below).
engine/core.py          problem discovery, expected-output generation + cache, running code, complexity fitting
engine/harness.py       runs a solution in a low-priority subprocess and records what it returns (test | record) or
                        times it (bench); memory guard (QRPAL_MEM_MB, default 2048)
engine/spec.py          fn()/cls() helpers used by tests.py files
engine/cpp.py           C++ problems (`language: cpp` in problem.md): compiles solution.cpp with the problem's
                        driver.cpp (binaries cached in .cache/cpp), runs it, grades the output
engine/cpp/qrpal.hpp    the C++ harness a driver.cpp includes: JSON, argument conversion, crash and memory guards,
                        benchmark timing
engine/compare.py       the one definition of "equal" (tolerances, unordered matching). Grading happens in the server
                        process for both languages: the learner's process never receives expected values
tools/validate.py       validates problems (reference passes, pinned answers agree, verify.py oracle agrees on every
                        test, starter compiles, benchmark runs, research graders pass, perf margin); --verify-report
tools/readme.py         regenerates the README topic table
problems/<topic>/       topic.json, lesson.md, drills.json + one folder per problem (problem.md, starter.py,
                        solution.py, tests.py, notes.md, verify.py; a C++ problem has starter.cpp, solution.cpp,
                        driver.cpp, and baseline.cpp when it is performance-graded)
problems/concepts.json  concept map (tag -> concept, home topic) behind the mastery levels
ROADMAP.md              the plan to ~400 problems and what is built so far
progress/state.json     the learner's saved progress (gitignored): keys solved:<t>/<p> {at, assisted, box, due},
                        stat:<t>/<p> {submits, fails}, drill:<t>/<id> {box, due, misses}, lesson:<t>, code:<t>/<p>
probes/, work/, .cache/ runtime output (gitignored)
```

## Adding topics / problems
Follow **CONTRIBUTING.md** exactly. In short:

- The syllabus comes from the reading list in README.md (the user keeps their own copies outside this repo; ask
  where if you need to read one) and from what candidates publicly report about quant research interviews.
- Write every problem **in your own words**. Use the books for which ideas matter, not for text: never paste a
  problem statement or solution from a book or a paywalled page.
- Don't label a problem as "asked at Jump" (or anywhere else) unless the user gives you a report saying so. These
  are practice problems on standard material.
- Ask for the **general** answer (a function of the parameters), so hidden parameter sets catch memorised numbers.
- The reference solution generates the expected outputs, so a wrong derivation silently becomes the "right" answer.
  Every problem ships a `verify.py`: the same functions by an independent method (enumeration, exact arithmetic, a
  different recursion, a seeded simulation), run by validation over every test including hidden ones. Also pin known
  textbook values with `expected=`, and test the regimes where references break (huge/tiny parameters, ties).
- Write `notes.md` for every problem: idea, derivation, usual mistakes, follow-ups.
- Every topic has a `lesson.md` (the topic from zero, with a reading plan) and a `drills.json` (concept cards), and
  problems at all three tiers: Easy = foundations, Medium = core, Hard = challenge.

Then:
```bash
python3 tools/validate.py <topic>
python3 tools/readme.py
```
and iterate until every problem prints `ok`. The server picks up new folders without a restart (expected outputs are
regenerated whenever a problem's files change).

## Conventions
- Python standard library only (no numpy): matrices are lists of lists and stay small. No pip dependencies, no build
  step, no frameworks. The engine stays in Python on purpose: a run costs about 20 ms of overhead and the server
  idles at 0% CPU, so the time in a long test is the learner's own Python, which the harness has to run anyway.
- C++ problems: C++20 and its standard library only, built with `$CXX`, else `clang++`, else `g++`. Their tests,
  expected values and tolerances are still written in `tests.py`. A compile error is reported like a Python import
  error (`compile_error`), with the learner's lines as `solution.cpp:LINE`.
- Test args/returns must be JSON-compatible. Float answers always carry a tolerance (`float=True`, `rtol=`, `atol=`).
- Math in problem.md / notes.md / topic.json: `\( inline \)` and `$$ display $$`. A single `$` is a dollar sign.
- Keep problem statements unambiguous: spell out conventions (sample vs population variance, annualisation factor,
  with or without replacement, who moves first), ties, empty cases and error return values.
- Don't modify `engine/` behavior without re-running `python3 tools/validate.py` for everything.
