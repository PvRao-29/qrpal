# Roadmap: QRPal to ~400 problems

Where QRPal is going, in the order it gets built. Each phase is a few sessions of work and leaves the app shippable.
Tick items off here as they land; `python3 tools/validate.py` stays green after every step.

**Start of the plan:** 13 topics, 180 problems, every one graded by equality with a reference answer.
**Now (2026-11-30):** 24 topics, 352 problems, every one checked against an independent oracle. Built: Phases 1b, 2, 5 and 6, and stat-arb from Phase 3 (without its research problems). Left: research-methods and the research problems (they need the research exemplar), cpp-performance (Phase 4) and the `mixed` topic (Phase 7).

## What changes, and why

| Gap | Change |
|---|---|
| Every problem has one right number. Real research has none. | **Research mode**: a problem hands over synthetic panels (years of returns and candidate features) and grades the *pipeline* on hidden future data and on null worlds with no signal in them. |
| Knowing the topic tells you the technique. | **Blind mode**: problems without their title, topic, tags or references, drawn across the syllabus, plus a `mixed` topic of problems that need several areas at once. |
| C++ is graded for correctness only. | **Performance problems**: a slow but correct `baseline.cpp` ships with the problem, and Submit requires a measured speedup over it on the same machine, as well as correct answers. An **Assembly** view shows what the compiler made of your code. |
| Statistics has 16 problems, the weakest area for most candidates. | Four new statistics topics (about 40 problems) plus a research-methodology topic. |
| "Solved" is binary (with or without help). | **Mastery levels 0–5 per concept**, computed from the evidence the app already records plus blind and on-time solves. |

### Mastery levels
Concepts live in `problems/concepts.json` (id, name, home topic, the tags that map to it). Problems and drill cards
map to concepts through their tags, or explicitly with `concepts:` in the frontmatter. A concept's level is the
highest one with evidence:

| Level | Meaning | Evidence |
|---|---|---|
| 0 | Unfamiliar | nothing yet |
| 1 | Recognise | a drill card on it recalled, or the technique named correctly in blind mode |
| 2 | Solve with help | a problem on it solved (any help) |
| 3 | Solve independently | a problem on it solved clean |
| 4 | Unfamiliar variation, on the clock | a clean solve inside the time limit in blind mode or in a review |
| 5 | Transfer | a clean blind solve of a problem *outside the concept's home topic* that needs it |

Level 5 is the one the curriculum is short of: knowing a Kalman filter is level 3; seeing that a stale-quote problem
in market making is latent-state estimation is level 5. The `mixed` topic exists to make level 5 reachable.

### Research mode grading
A research test calls the learner's function on training data and hands its output to a grader in `tests.py`,
which runs in the server and holds the hidden data (regenerated from a seed, never sent to the learner's process).
Graders score *validity*, not a number:
- out-of-sample net Sharpe on hidden future data, after the costs the grader charges;
- exposure checks (dollar and beta neutrality measured on the hidden period);
- **null worlds**: the same generator with the signal switched off. A pipeline that "finds" something there fails.
  This is what catches overfitting, p-hacking and look-ahead, objectively;
- false discoveries among the features it claims are real.

Run shows the full score card for the visible world only. Hidden worlds report pass or fail, so the holdout
cannot be tuned against: the holdout budget is part of the lesson.

### Performance grading (C++)
`perf: 2.0` in the frontmatter plus a `baseline.cpp`. Submit runs the correctness tests (checked build) first; if they
pass, the learner's build and the baseline's build (`-O2`, no checks) run the `perf_case()` from `tests.py`,
interleaved, best of several rounds each, and the speedup must reach the target. The reference must clear the target
with margin in validation. Portability: the machine may be ARM (NEON) or x86 (AVX), so SIMD problems are written for
auto-vectorisation and portable code, not intrinsics.

## Phases

### Phase 1: engine and formats  ← mostly done
- [x] Roadmap
- [x] Grading moved out of the learner's process: one comparison (`engine/compare.py`) for both languages, numeric
      ordering plus tolerant matching for unordered answers; expected values never reach the solution's process
- [x] Research tests: `grade=` / `ctx=`, graders in `tests.py`, score cards, CSV downloads (`/api/data/...`),
      hidden worlds report pass/fail per check only; validation requires the reference to pass every grader
- [x] Performance tests: `perf:` + `baseline.cpp` + `perf()`, interleaved speedup gate, 15% validation margin
- [x] Assembly view for C++ (`/api/asm`, the Asm button)
- [x] Blind mode (`#/blind`): no title, topic, tags, test names or refs; name-the-technique box; reveal and
      self-grade after the solve; probes tell the coach not to name the technique
- [x] Concepts (`problems/concepts.json`, 62 concepts covering all 304 tags) and the Mastery page; solve records
      gain `ever: {clean, fast, blind}`
- [x] `verify.py` independent oracles, run by validation over every test (see Phase 1b)
- [ ] Exemplar research problem (`research-methods/find-the-signal`): null worlds, costs, beta neutrality; tune
      thresholds so the reference passes with margin and a naive pipeline fails
- [ ] Exemplar performance problem (`cpp-performance/aos-vs-soa`)
- [ ] Fresh hidden parameter sets for assessments (reviews, blind mode): `tests(seed)` so a re-attempt meets
      cases it has never seen, instead of hidden cases it may have seen fail once
- [ ] Topics with `"blind": true` hide tags in the normal view until solved (for `mixed`)

### Phase 1b: independent verification of the existing 180  ✓ done (every problem has an oracle)
An external audit (2026-11-30) found three numerical bugs that the pinned values missed, because pins sit on
textbook-sized cases and the bugs lived in extreme regimes. All three are fixed, with tests and oracles:

| Finding | Status |
|---|---|
| EM lost coin B's responsibilities (`1 - r` rounds to 0): ZeroDivisionError within the constraints | fixed: log-space weights per coin; decimal oracle; property checks |
| Binomial test: `p0^j` underflowed while the pmf was representable (p-value 0 instead of 1e-298) | fixed: log pmf + log-sum-exp; exact Fraction oracle |
| Beta posterior: `C(N, j)` overflowed a double for strong priors (N > ~1030) | fixed: log-space sum; exact integer oracle; bound stated |
| Circular validation (expected values recorded from the reference) | fixed: every problem has a `verify.py` oracle or a model pinning every test (progress below) |
| Validator trusted `zip()` over results | fixed: result count and order checked |
| Unordered comparison sorted floats by their text | fixed: numeric order + tolerant matching (no current problem used it) |
| Hidden cases shown after a pass | fixed: passed hidden cases stay hidden; failed ones are shown for debugging |
| Learner's process could read the expected values | fixed: grading happens in the server process |
| Trade signing called "Lee-Ready" | fixed: labelled a simplified variant; notes already explained the difference |
| PSR read as a posterior probability | fixed: stated as a confidence level, with the flat-prior caveat and serial dependence |
| Significance-threshold sample size vs power | fixed in notes (50% vs 80% power); a power problem is in Phase 2 |

**Oracle progress** (`python3 tools/validate.py --verify-report`):

| Topic | Oracles | Notes |
|---|---|---|
| statistics | 16 / 16 | 316 tests checked; the audit's three bugs were the only disagreements |
| regression | 12 / 12 | 267 of 270 tests checked (3 large-n cases skipped by design); no disagreements |
| probability | 14 / 14 | 269 of 278 tests checked; found and fixed two references that lost digits for tiny p (1 - (1 - p)^n), new pinned tests |
| expectation | 14 / 14 | 282 of 294 tests checked (the skipped are sizes only the fast method reaches); no disagreements; Threes' "keep the lowest dice" and avoid-multiples' cut-off confirmed by brute force |
| markov-chains | 13 / 13 | 247 of 258 tests checked (skipped: 10^7-scale barriers, billion-sized queues, long bold-play cycles); no disagreements |
| math-toolkit | 14 / 14 | 333 of 336 tests checked; no disagreements |
| linear-algebra | 15 / 15 | 377 of 379 tests checked (skipped: n = 2500 and 3000 determinants); no disagreements |
| time-series | 14 / 14 | 296 of 308 tests checked (skipped: long series the batch Gaussian and exact sums cannot reach, an order-1500 fit); no disagreements; fit-ar1's perfect-fit case now specified and tested |
| backtesting | 16 / 16 | 453 of 469 tests checked; two references fixed for digits lost at tiny inputs (up_down_net, prob_any_false_positive), with pinned tests and a warning in each statement; the backtester checked against an explicit cash-and-units ledger |
| ml-fundamentals | 12 / 12 | 251 of 257 tests checked; the kernel smoother no longer returns None when the raw weights underflow (the ratio is well defined): reference, statement, tests and notes now teach the rescaling instead |
| market-making | 14 / 14 | 272 of 277 tests checked; no disagreements; the order book (one pinned value before) checked against a naive flat-list engine |
| algorithms | 14 / 14 | 246 of 281 tests checked (brute force: the methods each problem forbids); no disagreements; the skipped tests are the large timing inputs |
| cpp-low-latency | 12 / 12 | every test (231) pinned from a plain Python model in tests.py (dict-of-lists book, struct encoder, Fraction arithmetic, bit loops); validation now counts a fully model-pinned problem as checked |

Work: a `verify.py` for each remaining problem, by topic, each by a method different from the
reference, covering the hidden tests, plus property checks where an invariant exists. Every oracle disagreement is
investigated before either side is trusted. `python3 tools/validate.py --verify-report` tracks progress.
C++ references also get a differential run against their Python models on randomised inputs.

### Phase 2: statistics, in depth (~40 problems)  ✓ done (40 problems)
Four topics, each with its own lesson and drills, placed after `statistics` on the path.

**`estimation` — Estimation and inference (14).** ✓ built 2026-11-30 (365 of 370 tests oracle-checked). Method of moments for a gamma · MAP vs MLE under a normal prior ·
Fisher information and the Cramér–Rao bound · median vs mean: asymptotic relative efficiency · Rao–Blackwellising a
Poisson zero · Neyman–Pearson most powerful test · power and sample size · likelihood ratio tests and Wilks ·
dividing by n−1, n or n+1 (bias vs MSE) · Wald, score and likelihood intervals · exact coverage of the Wald interval
(Hard) · peeking: Type I error under repeated looks, Pocock boundaries (Hard) · Newton/Fisher scoring for a censored
sample with observed-information standard errors (Hard) · sufficiency and the exponential family.

**`resampling` — Asymptotics and resampling (10).** ✓ built (240 of 240 tests oracle-checked). Delta method for a ratio · how many simulations (Monte Carlo
error) · Slutsky and the t-statistic's small-sample coverage · jackknife bias and variance · the exact bootstrap by
enumeration · bootstrap intervals from given resamples (percentile, basic, BCa) · exact sign-flip and permutation
tests for a paired difference · where the bootstrap fails: the maximum (Hard) · Edgeworth and Cornish–Fisher
corrections (Hard) · bootstrapping a Sharpe ratio (Hard).

**`dependent-data` — Dependent observations (8).** ✓ built (238 of 241). Effective sample size under AR(1) · overlapping returns and the
Hansen–Hodrick factor · long-run variance of an ARMA · kernel and bandwidth choice for HAC (Andrews plug-in) · the
moving-block bootstrap's variance · the stationary bootstrap · spurious regression of random walks (Hard) · Stambaugh
bias in predictive regressions (Hard).

**`high-dim-stats` — High-dimensional statistics (8).** ✓ built (203 of 203). Marchenko–Pastur edges · James–Stein · Ledoit–Wolf shrinkage ·
eigenvalue clipping of a correlation matrix · ridge degrees of freedom · out-of-sample variance of an estimated
minimum-variance portfolio · the exact risk of James–Stein (Hard) · factor-model covariance by PCA (Hard).

### Phase 3: research methodology and statistical arbitrage (~45 problems, research mode heavy)  ← stat-arb built; research-methods next
**`research-methods` — Experimental research methodology (20).** Bonferroni, Šidák, Holm · effective number of
trials from correlated strategies · deflated Sharpe ratio · minimum backtest length · haircut Sharpe ratios ·
Benjamini–Yekutieli under dependence · power of a backtest · survivorship bias · the winner's curse in strategy
selection · out-of-sample decay of the best in-sample strategy · CUPED and paired designs for execution experiments ·
the holdout budget · White's reality check from given bootstrap indices (Hard) · probability of backtest overfitting
by CSCV (Hard) · structural breaks: Chow and CUSUM (Hard) · research problems: find the signal (exemplar), the
parameter sweep, is the alpha real, the decaying signal, the regime that ended.

**`stat-arb` — Statistical arbitrage (25).** ✓ 22 built (444 of 444 tests oracle-checked); the three research problems wait for the research exemplar. Hedge ratio by OLS and by total least squares · spread z-score · OU half-life
from an AR(1) fit · dollar vs beta neutral · cross-sectional ranks and demeaning · Engle–Granger with an ADF statistic ·
OU maximum likelihood · optimal OU entry and exit bands · PCA residuals and s-scores · factor neutralisation ·
combining signals by IC and correlation · alpha decay and the holding horizon · smoothing a signal against turnover ·
Fama–MacBeth · the fundamental law with a transfer coefficient · quantile spread portfolios · capacity under
square-root impact · Johansen for two assets (Hard) · Hayashi–Yoshida covariance for asynchronous trades (Hard) · the
Epps effect (Hard) · a no-trade band for a mean-reverting signal with costs (Hard) · research problems: pairs search
across a universe with multiple testing, cross-sectional reversal after costs, the crowded factor.

### Phase 4: C++ performance engineering (25, performance-graded)
**`cpp-performance`.** Array of structs vs struct of arrays (exemplar) · branchless min, max, clamp · counting bits ·
hoisting and aliasing (`__restrict`) · reserve vs reallocation · multiple accumulators and FP reassociation ·
Eytzinger binary search · cache-blocked transpose · loop order in matrix multiply · sorted vs unsorted (branch
prediction) · constexpr tables (CRC at compile time) · arena allocator · small vector with inline storage · radix sort of
ticks · bitset price levels with count-trailing-zeros · SWAR integer parsing · Kahan and pairwise summation
(precision) · fast exp with an error bound · false sharing and padded counters (threads) · thread-local shards vs a
shared atomic · seqlock · an intrusive order list in a pool · devirtualisation (`std::function` vs templates) ·
reading the assembly: which loop vectorised · a full feed handler under a latency budget (Hard).

### Phase 5: derivatives, numerical methods, portfolio optimisation (~60)  ✓ done (60 problems)
**`derivatives` (25).** ✓ built (500 of 503 tests oracle-checked). Put–call parity arbitrage · replication from payoffs · one-step binomial · Black–Scholes and
its Greeks · CRR convergence · American put and its exercise boundary · implied volatility · delta-hedging P&L and
gamma–theta · digitals as call spreads · Breeden–Litzenberger densities · variance swap by log-contract replication ·
barriers by reflection · Asian options with a control variate · Black-76 · Margrabe · forward variance and the term
structure · discrete hedging error · pathwise and likelihood-ratio Greeks · Longstaff–Schwartz from given paths (Hard)
· Crank–Nicolson for the BS PDE (Hard) · Dupire local volatility on a grid (Hard) · Heston by Fourier inversion (Hard).

**`numerical-methods` (20).** ✓ built (every test oracle-checked). Catastrophic cancellation, log1p and expm1 · log-sum-exp · ULPs and machine epsilon ·
Kahan summation · stable quadratic roots · finite-difference step size · Richardson extrapolation · cubic splines ·
Brent's method · golden section · Gauss–Legendre and Gauss–Hermite · RK4 vs Euler · condition numbers ·
antithetic and control variates · importance sampling for a tail · van der Corput and Halton · radix-2 FFT ·
BFGS · tridiagonal (Thomas) solves (Hard) · Higham's nearest correlation matrix (Hard).

**`portfolio-optimization` (15).** ✓ built (310 of 310). Risk contributions · tangency portfolio · two-fund theorem · risk parity ·
long-only mean–variance by active set · Black–Litterman · no-trade region under costs · turnover penalty and the soft
threshold · maximum diversification · hierarchical risk parity · CVaR by linear programming (Hard) · robust
mean–variance (Hard) · multi-asset and fractional Kelly · tracking error · estimation error and the 1/N benchmark.

### Phase 6: general mathematics, information, games (~50)  ✓ done (50 problems)
**`combinatorics` (25).** ✓ built (653 of 684 tests oracle-checked; the rest are sizes no oracle reaches). Ballot problem · Catalan objects · capped stars and bars · Burnside necklaces and bracelets ·
tilings and linear recurrences · generating functions for change-making · partitions into distinct parts · Stirling
numbers and surjections · Pólya counting · Josephus · reflection for lattice paths · cycles and records of a random
permutation · coupon collector variance · Mahonian numbers · CRT and modular inverses · Cayley's formula and Prüfer
codes · Eulerian numbers · hypercube random walks · sum-over-subsets DP · inequality-driven optimisation (Hard set).

**`information-theory` (10).** ✓ built (279 of 279). Entropy and Huffman codes · KL between Gaussians · mutual information of a bivariate
normal · the horse race and Kelly's doubling rate · side information is worth its mutual information · binary
symmetric channel capacity · log-loss as a proper score · maximum-entropy fitting · the bias of plug-in mutual
information · transfer entropy for lead–lag.

**`game-theory` (15).** ✓ built (351 of 352). Mixed Nash in 2×2 games · zero-sum games by LP · dominance · second-price auctions and revenue
equivalence · first-price bid shading · the winner's curse · Cournot, Bertrand, Stackelberg · Rubinstein bargaining ·
war of attrition · the Kyle model (Hard) · the secretary problem with k picks · Pig and optimal dice play · Nim and
Sprague–Grundy · LP duality and complementary slackness.

### Phase 7: transfer
- [ ] **`mixed` — Cross-domain (15–20), all blind.** Each needs two or three areas, written as a situation rather than
      a technique: a regime-switching signal (HMM filtering in disguise), stale quotes as latent state, capital
      allocation across desks (shrinkage plus Kelly), fill probability from queue position (Markov chain plus order
      book), pricing a bet on tomorrow's volatility (GARCH plus options), inventory in an auction (DP plus game theory).
- [ ] Audit the existing 180 statements: mark `blind: yes` on those that don't name their technique, and rewrite the
      ones that could.
- [ ] Tune the mastery evidence rules against real use.

## Totals
| | Problems |
|---|---|
| Today | 180 |
| Phase 2 | +40 |
| Phase 3 | +45 |
| Phase 4 | +25 |
| Phase 5 | +60 |
| Phase 6 | +50 |
| Phase 7 | +18 |
| **Target** | **~418** |
| **Built so far** | **352** (180 + 172) |

The bar does not drop to hit the number: every problem still has a cross-checked reference, pinned values, hidden
parameter sets and notes (CONTRIBUTING.md).
