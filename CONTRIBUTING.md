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
A problem solved in C++ has `starter.cpp`, `solution.cpp` and a `driver.cpp` instead of the two `.py` files: see
[C++ problems](#c-problems).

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
language: cpp                 # only for a problem solved in C++ (see "C++ problems"); leave it out for Python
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

## C++ problems
Problems about order books, execution and low-latency code are written and graded in C++20. Everything above still
applies: the same `problem.md`, `notes.md` and `tests.py`, the same test options, the same validation. A C++ problem
says `language: cpp` in its frontmatter and has these files:

```
<problem-slug>/
  problem.md        # frontmatter includes  language: cpp
  starter.cpp       # what the learner sees: standard C++ only
  solution.cpp      # the reference
  driver.cpp        # glue: registers the functions and classes that tests.py calls
  tests.py          # still Python: inputs as JSON values, pinned answers, scale()
  notes.md
```

`problems/cpp-low-latency/ring-buffer/` is the worked example. Copy it.

**How a run works.** The learner's code is written to a temp folder as `solution.cpp`, next to a copy of
`driver.cpp`, and compiled with `-std=c++20 -O2` (the compiler is `$CXX`, else `clang++`, else `g++`). The binary
runs every test and writes what the code returned as JSON. The comparison with the expected value then happens in
Python (`engine/compare.py`), by the same rules as for a Python problem: `float=`, `rtol=`, `atol=`, `compare=` and
`expected=` mean exactly what they mean above. Binaries are cached in `.cache/cpp/`, so only changed code is
recompiled (about a second).

### starter.cpp and solution.cpp
- **starter.cpp**: the required signatures, a one-line comment each, and `throw std::logic_error("not implemented");`
  as every body. Include what the signatures need (`<optional>`, `<vector>`, `<stdexcept>`). No QRPal headers and no
  `main()`: it must read like a file the learner could have started themselves.
- **solution.cpp**: the reference. Its opening comment gives the idea and the time and space complexity. Verify it
  as you would a Python reference; for a data structure, the simplest independent check is a model in plain Python
  inside `tests.py` that pins `expected=` (see the ring buffer).

### driver.cpp
The driver names what the tests may call and says how each JSON argument becomes a C++ value. It includes
`qrpal.hpp`, then the learner's file, and is 15 to 40 lines:

```cpp
#include "qrpal.hpp"
#include "solution.cpp"          // the learner's code is compiled under this name

// A struct of the solution's own travels as a list: tests.py writes a Fill as [price, quantity].
template <> struct qrpal::Codec<Fill> {
    static Fill read(const Json& j) {
        auto [price, quantity] = Codec<std::pair<long long, long long>>::read(j);
        return {price, quantity};
    }
    static void write(std::string& s, const Fill& f) { Codec<std::pair<long long, long long>>::write(s, {f.price, f.quantity}); }
};

int main(int argc, char** argv) {
    using qrpal::Args, qrpal::out, qrpal::none;
    qrpal::Runner r;

    // A function: convert each argument, call the solution, wrap the result in out(...).
    r.fn("notional", [](const Args& a) { return out(notional(a.get<std::vector<Fill>>(0))); });

    // Shorthand for a function with a benchmark: the arguments are converted from its signature, before the clock starts.
    r.fn("vwap", vwap);

    // A class: how to build one from the test's init list, then one lambda per method the tests call.
    r.cls<Position>("Position",
        [](const Args& a) { return Position(a.get<std::string>(0)); },
        {
            {"apply", [](Position& p, const Args& a) { p.apply(a.get<Fill>(0), a.get<bool>(1)); return none(); }},
            {"quantity", [](Position& p, const Args&) { return out(p.quantity()); }},
            {"last", [](Position& p, const Args&) { return out(p.last()); }},
        });

    return r.run(argc, argv);
}
```

- Every callback returns `out(value)`, or `none()` after calling a `void` function.
- The `using` line sits inside `main` on purpose: there, `Args`, `out` and `none` hide anything the learner happened
  to give the same name.
- Keep one registration per line. A mistake inside the learner's file is reported as `solution.cpp:LINE`. A missing
  method or a wrong signature surfaces as an error on a line of `driver.cpp`, and the learner is told to check the
  names and signatures in the statement, so the statement must give them exactly.
- `Codec` is only needed for types of your own (the example's `Fill`). Most drivers do not have one.

What `a.get<T>(i)` reads and `out(x)` writes:

| in tests.py | `a.get<T>(i)` | `out(x)` |
|---|---|---|
| `True`, `False` | `bool` | `bool` |
| an integer | `int`, `long long`, `std::size_t` or any other integer type, range-checked | the same types |
| a number | `double` (an integer is accepted too) | `double`, with 17 significant digits |
| a string | `std::string`; `char` for a single character | `std::string`, `const char*`, `std::string_view`, `char` |
| a list | `std::vector<T>`, nested as deep as you like | `std::vector<T>` |
| a list of fixed length | `std::pair<A, B>`, `std::tuple<...>` | the same types |
| `None` | `std::optional<T>` becomes `std::nullopt` | an empty `std::optional<T>`; `none()` for a void method |
| a dict with string keys | `std::map<std::string, T>` | `std::map<std::string, T>` |
| anything | `qrpal::Json`, the raw value | `qrpal::Json` |

A missing argument or one of the wrong type becomes that test's error and names the place
(`argument 0[3]: expected an integer, got 1.5`). NaN and infinities are written as the strings `"nan"`, `"inf"` and
`"-inf"`, which is what the Python harness does.

### Conventions
- **Prices are integers.** Pass and return prices as a whole number of ticks in a `long long`, never as a `double`,
  wherever two prices must compare equal or key a container. Quantities, sizes, sequence numbers and timestamps are
  `long long` too. Keep `double` for answers that really are real numbers (a VWAP, a ratio).
- **"No answer" is `std::optional`,** which the tests see as `None`. Never a sentinel such as -1 or 0.
- **No state between tests.** No globals or statics in the solution or the driver: all tests of a run share one
  process, and each class test builds a fresh object.
- **Standard library only.** Nothing reads standard input. What the code prints (`std::cout` or `printf`) is
  captured per test and shown with the result, the last 2,000 characters of it.
- **Float answers still need `float=True` or `rtol=`.** A `double` is written with 17 significant digits and
  compared in Python like any other float; validation rejects a float answer without a tolerance. The last bits
  differ between compilers and math libraries, so an exact comparison would not be portable anyway.
- **Put the basic tests first.** A crash ends the process: the test that crashed gets the explanation and the tests
  after it are reported as not run.

**What the checked build catches.** Graded runs are compiled with the standard library's own checks switched on
(`_LIBCPP_HARDENING_MODE_EXTENSIVE` for libc++, `_GLIBCXX_ASSERTIONS` for libstdc++). An out-of-range `[]` on a
`vector`, `string`, `array`, `span` or `deque`, `front()` / `back()` / `pop_back()` on an empty container, reading an
empty `optional` and an invalid iterator range all stop the test with an explanation instead of returning garbage.
The harness also reports segmentation faults, stack overflow from runaway recursion, `abort()` and failed
`assert`s, any exception that escapes (with its type and `what()`), memory above `QRPAL_MEM_MB` (default 2048) and
the time limit. A function that can fall off its end without a `return` is a compile error.

It does **not** catch everything, because no sanitizer is used: an out-of-range index on a raw array or pointer that
lands in valid memory, a use after free, an uninitialised read, signed overflow and data races go unnoticed, and on
ARM an integer division by zero quietly returns 0. Write references with standard containers, and give the edge
cases tests of their own.

### The Complexity benchmark
`scale(n)` and `SCALE` work as for Python, with these differences:

- The benchmark binary is the plain `-O2` build, without the library checks, so the times are those of the code as
  it would ship.
- For each size the binary first measures memory (the peak of extra heap bytes during one run, counted in
  `operator new`), then time (the best of several samples; a small input is repeated until a sample takes about
  0.1 s). For a class spec one run means building the object and executing every op, so the object's own storage
  is part of the memory figure.
- C++ is fast, and the fit treats anything under 2 microseconds as too small to measure. Pick sizes whose smallest
  run takes at least 20 microseconds: thousands of ops, or vectors of \(10^5\) elements and up.
- The harness adds a few nanoseconds per op. That shifts the constant, not the class.
- A function that takes a large input should be registered with the shorthand, `r.fn("vwap", vwap);`. With a
  lambda, the conversion of the arguments (a copy of the input) is timed and counted as if it were the solution's.
- Let `n` scale whatever a poor solution pays for. The ring buffer's benchmark grows the *capacity* with `n`: with
  a small fixed buffer, an implementation that shifts its elements on every pop would look as good as the real one.

## Validate
```bash
python3 tools/validate.py <topic>             # or <topic>/<problem>, or nothing for all
python3 tools/readme.py                       # regenerate the README topic table
```
Validation generates expected outputs, checks the reference passes (including every pinned value), that float
answers carry a tolerance, that there are hidden tests, that the starter compiles and that the benchmark runs. It
also checks each topic's `drills.json` and reports whether it has a lesson. For a C++ problem the reference and the
starter must both compile with `driver.cpp` (the compiler's errors are printed under the problem), and the starter
is expected to fail its first test with "not implemented". Validating C++ problems needs a C++20 compiler.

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
