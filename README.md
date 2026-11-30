# QRPal

*Derive it on paper. Prove it in code.*

A local LeetCode-style training app for **quant research**, from the ground up, built around what a quant researcher
at a firm like Jump Trading is expected to know cold. It is a curriculum rather than a question bank:

- **A path from zero.** Each topic (probability, statistics, regression, linear algebra, time series, backtesting,
  market making, ...) starts with a lesson and a reading plan, then problems in three tiers: Easy (foundations),
  Medium (core) and Hard (challenge).
- **Derive it, then prove it.** Every problem asks for the **general** answer as a function and grades it against
  hidden parameters with numeric tolerances, so a memorised number doesn't pass.
- **Gap sealing.** Rapid-fire concept drills on a spaced-repetition schedule; solved problems come back for review,
  sooner if you needed help; a "Your gaps" view shows the concepts you keep missing.
- **Concept notes** for each problem (the derivation, the usual mistakes, the follow-ups an interviewer asks next),
  hidden until you solve it or choose to reveal them.
- A problem timer, a mock-interview button, a complexity profiler and resizable panes.
- **An AI coach.** Click **Probe** and Claude Code coaches you at the level you pick, from a one-line nudge to the
  full derivation.

## Quick start
```bash
git clone <this repo> && cd qrpal
python3 server.py
# open http://localhost:8765
```
Python 3.9+ and nothing else. Solutions use the standard library only.

### With Claude Code (recommended)
```bash
claude            # in the repo root
> let's practice
```
Claude starts the server and watches the **Probe** button. When you click it, Claude answers in the terminal at the
level you chose. See [CLAUDE.md](CLAUDE.md) for the protocol. Without Claude Code, Probe still copies a ready-made prompt
to your clipboard.

## Keyboard
| | |
|---|---|
| Cmd/Ctrl + Enter | Run visible tests |
| Cmd/Ctrl + Shift + Enter | Submit (hidden parameter sets too) |
| Cmd/Ctrl + I | Probe |
| Alt + P | Pause / resume timer |
| Alt + F | Focus the editor (hide the problem and the list) |
| Esc | Close dialogs |

Every pane is resizable: drag the dividers between the list, the problem, the editor and the output (double-click a
divider to reset it). Sizes are remembered.

## What Jump's QR interviews test
Jump Trading doesn't publish its interview format. Candidate reports on
[Glassdoor](https://www.glassdoor.com/Interview/Jump-Trading-Interview-E251744-RVW95153125.htm) and
[1point3acres](https://www.1point3acres.com/interview/company/jumptrading/quant) are anonymous and vary by office and
year, but they keep describing the same mix: probability and brainteasers (conditional probability, expected values,
dice), statistics and OLS (regression properties, correlation bounds, confidence intervals), ML fundamentals (ridge,
lasso, gradient descent), coding, and for some desks microstructure and backtesting. QRPal's topics follow that mix
and go deeper, since doing the job well needs more than passing the screen. The problems themselves are practice
problems on standard material, not reported Jump questions.

## Topics
1 problems across 1 topics.

| Topic | Problems |
|---|---|
| **Markov Chains & Martingales** | Waiting for a Streak |

## Reading list
The syllabus draws on these. The problems are written from scratch; the books are where to read more.

- Xinfeng Zhou, *A Practical Guide to Quantitative Finance Interviews* (the "green book")
- Frederick Mosteller, *Fifty Challenging Problems in Probability*
- Matthew Conroy, *A Collection of Dice Problems*
- Max Dama, *Max Dama on Automated Trading*
- MIT Sloan Business Club, *Quant Bible*
- Dirk Bester, *An Interview Primer for Quantitative Finance*
- Daniel Palomar, *Backtesting Portfolios* (HKUST MAFS5310 slides)
- Zico Kolter and Chuong Do, *Linear Algebra Review and Reference*

## How it works
```
app/index.html     single-page UI (CodeMirror editor, Markdown + KaTeX problems)
server.py          tiny HTTP API
engine/harness.py  runs your code in an isolated subprocess (tests / record / benchmark modes)
engine/core.py     discovers problems, generates + caches expected outputs, fits complexity curves
problems/          one folder per topic, one folder per problem
```
Your progress is saved by the server in `progress/state.json`: solved problems, review dates, drill history, the code
in every editor, timers, theme and layout. It survives browser restarts, other browsers and `127.0.0.1` vs
`localhost`. The server also keeps `state.json.bak` and a dated copy per day in `progress/backups/` (last 14).
Progress is personal: `progress/` is gitignored and never committed, so everyone who clones the repo starts with their
own empty progress, created the first time they run the server. To move your progress to another machine, copy the
`progress/` folder across yourself.
The latest code you ran for each problem is also written to `work/<topic>/<slug>.py`.

Solutions run in a separate low-priority process with a time limit and a 2 GB memory guard (`QRPAL_MEM_MB`), at most
two at a time. The server idles at 0% CPU and a submit adds about 20 ms of overhead on top of your own code.

## Contributing
New topics and problems are just folders. See [CONTRIBUTING.md](CONTRIBUTING.md), then run
`python3 tools/validate.py <topic>`. Easiest way: open Claude Code in the repo and describe the topic or problem you
want. Write problems in your own words and cross-check every reference solution against an independent method.

## Disclaimer
Not affiliated with Jump Trading or any other firm. Problems are original practice problems on standard material and
may differ from what you'll see in an interview.

## License
MIT
