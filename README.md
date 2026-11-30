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
- **Python and C++.** Research and maths problems are solved in Python; order-book, feed-handler and low-latency
  problems are solved in C++, compiled and graded the same way (with a checked build that reports out-of-range
  indexing, crashes and runaway memory instead of hanging).
- A problem timer, a mock-interview button, a complexity profiler, resizable panes and colour themes (Cursor Dark
  Midnight by default, plus Gruvbox, Tokyo Night, Catppuccin, Dracula, One Dark, Nord, Solarized and light themes).
- **An AI coach.** Click **Probe** and Claude Code coaches you at the level you pick, from a one-line nudge to the
  full derivation.

## Quick start
```bash
git clone <this repo> && cd qrpal
python3 server.py
# open http://localhost:8765
```
Python 3.9+, standard library only. Problems in the C++ topic also need a C++20 compiler: `clang++` from the Xcode
Command Line Tools (`xcode-select --install`) on macOS, or `g++` 10+ on Linux. Set `CXX` to pick a specific one.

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
352 problems across 24 topics.

| Topic | Problems |
|---|---|
| **Math Toolkit** | Counting Without Listing, Geometric Series, Compounding and Log Returns, Race to the Target, Letters and Envelopes, Taylor Polynomials, Newton and Bisection, Trapezoid and Simpson, Expectation by Integration, Allocation with a Budget, Trailing Zeros of a Factorial, The Poisoned Bottle, Normal Quantiles to Nine Digits, Allocation with Caps |
| **Numerical Methods** | Small Returns, Lost Digits, Log-Sum-Exp and the Softmax, Counting Doubles, Summing Without Losing Pennies, Quadratic Roots That Keep Their Digits, How Small Should h Be?, Richardson Extrapolation, Natural Cubic Splines, Brent's Method, Golden-Section Search, Gauss–Legendre and Gauss–Hermite, Euler, Runge–Kutta and Stiffness, Condition Numbers, Antithetic and Control Variates, Importance Sampling for a Tail, Van der Corput and Halton, The Fast Fourier Transform, BFGS with a Line Search, Tridiagonal Solves, The Nearest Correlation Matrix |
| **Probability & Bayes** | Counting, Complements and Unions, At Least One Is Heads, The Two-Headed Coin, Test, Then Test Again, Will They Meet?, The Drunk Passenger, Birthday Pairs and Birthmates, Highest and Lowest of k Dice, Majority Vote, Price the Bet, Adding Uniforms Until You Pass x, The Longest Run, The Best of n, Seen One at a Time, Three on the Same Birthday |
| **Combinatorics** | Leading by a Factor, Mountain Ranges, Sharing With Limits, Tiling a Strip, The Last One Standing, Combining Congruences, Paths That Respect a Barrier, Necklaces and Bracelets, Ways to Make Change, Distinct Parts and Odd Parts, Stirling Numbers and Onto Maps, Colouring a Cube, Cycles of a Random Permutation, Collecting Coupons Before a Deadline, Counting Inversions, Labelled Trees and Their Codes, Permutations by Descents, Walking the Hypercube, Sums Over Subsets, Forbidden Positions, Ballots With Many Candidates, Binomials Modulo a Prime, Allocation at the Optimum, Permutations Avoiding a Pattern, Connected Labelled Graphs |
| **Expectation & Dice Games** | Noodle Loops, Taking Turns, Collecting Every Face, Sums of Dice, Roll Again?, Hedging a Series, Craps with n-Sided Dice, Drop Dead, Running Total, Stop Before You Bust, A Turn of Pig, Red and Black, Never Land on a Multiple, Threes |
| **Markov Chains & Martingales** | Moving a Distribution, Condition on the First Step, Waiting for a Streak, Gambler's Ruin, Time to Absorption, Stationary Distribution, Running Sum Divisible by n, Ticket Line, Brownian Exit, Waiting for a Pattern, Bold Play, Mixing Time, Variance of an Exit Time |
| **Information Theory** | Entropy and Huffman Codes, KL Divergence Between Gaussians, Bits in a Correlated Signal, The Horse Race and the Doubling Rate, What a Tip Is Worth, Channel Capacity by Blahut-Arimoto, Log Loss Is a Proper Score, Maximum Entropy with a Known Mean, The Bias of Plug-in Mutual Information, Transfer Entropy and Lead-Lag |
| **Game Theory and Auctions** | Peeling Off Dominated Strategies, Every Equilibrium of a 2x2 Game, Take-Away Games and Grundy Numbers, Second-Price Auctions and Reserve Prices, Solving a Zero-Sum Game, Certifying an LP Optimum, Shading Your Bid, Bidding on a Shared Value, Competing on Quantity, Price and Timing, Splitting a Pie, One Offer at a Time, Who Blinks First, The Secretary Problem with k Picks, Correlated Equilibrium by Linear Programming, Racing to the Target at Pig, The Insider and the Market Maker |
| **Statistics & Inference** | Describe a Sample, Four Distributions, Confidence Interval for a Mean, Maximum Likelihood by Hand, The Locomotive Problem, Exact Binomial Test, Combining Two Estimators, Within and Between, Moments of a Normal, Running Mean and Variance, Spurious Correlation, False Discoveries, Updating a Coin's Bias, Exact Permutation Test, Two Coins, Hidden Labels, Knowing When to Stop |
| **Estimation and Inference** | Matching Moments, The Prior's Pull, Divide by What?, Tilting a Distribution, What the Bins Remember, Median or Mean?, Improving a Crude Estimator, The Most Powerful Test, How Many Observations?, Twice the Log Ratio, Three Ways to an Interval, Does 95% Mean 95%?, Just One More Look, Still Alive at the End |
| **Asymptotics and Resampling** | Delta Method for a Ratio, How Many Simulations?, Jackknife Bias and Variance, Slutsky's Promise at Small n, The Exact Bootstrap, Three Intervals from One Set of Resamples, Exact Sign-Flip Test, Where the Bootstrap Breaks: the Maximum, Edgeworth and Cornish-Fisher for a Skewed Mean, Bootstrapping a Sharpe Ratio |
| **Regression** | Covariance and Correlation, The Two Regression Lines, What the Residuals Must Satisfy, Regression to the Mean, OLS with Standard Errors, You Stacked the Data Twice, The Variable You Left Out, Collinear Regressors, R-squared from Three Correlations, Leave-One-Out Without Refitting, Standard Errors You Can Believe, Least Squares That Survives Collinearity |
| **ML Fundamentals** | Scoring a Forecast, Standardise Without Leaking, Nearest Neighbours, How Much to Shrink, Ridge Regression by Hand, Choosing a Penalty by Cross-Validation, Gradient Descent and Its Speed Limit, The Best Split, Lasso and the Soft Threshold, Logistic Regression by Newton's Method, Boosting Stumps, Momentum and the Square Root of Kappa |
| **Linear Algebra** | Dot, Norm, Angle, Matrix Products and Traces, Solve a Linear System, How Many Solutions?, Gradient of a Quadratic, Determinant by Elimination, Eigenvalues on Sight, Projection onto a Column Space, Gram-Schmidt and QR, Is This a Valid Covariance Matrix?, Correlated Draws, First Principal Component, Full Spectrum of a Symmetric Matrix, Minimum-Variance Portfolio, Least Squares Without Full Rank |
| **High-Dimensional Statistics** | How Big Can Noise Eigenvalues Get?, Shrinking Many Means at Once, Buying Degrees of Freedom, How Far to Shrink a Covariance Matrix, Cleaning a Correlation Matrix, The Price of an Estimated Covariance, Exactly How Much James–Stein Saves, A Factor Model from PCA |
| **Time Series & Signals** | Returns and Lags, AR(1) Moments, Exponential Moving Average, Rolling Z-Score, Fitting an AR(1), Online Regression, Autocorrelation and the Root-Time Rule, Information Coefficient, EWMA and GARCH Volatility, Pairs Spread, Tracking a Hidden Level, A Dynamic Hedge Ratio, Yule-Walker by Levinson-Durbin, Variance Ratio Test |
| **Dependent Observations** | How Many Observations Is That, Really?, Overlapping Returns, Long-Run Variance of an ARMA, How Many Lags? The HAC Bandwidth, The Block Bootstrap, Exactly, The Stationary Bootstrap, Regressing One Random Walk on Another, A Persistent Predictor |
| **Backtesting & Risk** | Equity Curve and CAGR, Volatility and the Drag on Growth, Sharpe Ratio and How Long to Believe It, Expectancy, Hit Rate and Breadth, Maximum Drawdown and Time Under Water, Bets, Holding Periods and Concentration, Look-Ahead Bias and the One-Bar Lag, Volatility Targeting Without Look-Ahead, Walk-Forward Splits and Purged K-Fold, Value at Risk and Expected Shortfall, Diversification and the Correlation Floor, Kelly Sizing, Write the Backtester, The Best of N Backtests, The Probabilistic Sharpe Ratio, Combinatorial Purged Cross-Validation |
| **Statistical Arbitrage** | Pairs by Distance, Which Way to Regress, Is Today in Its Own Window?, Half-Life in Calendar Time, Neutral in Dollars or in Beta, Ranking the Cross-Section, Engle and Granger, OU by Maximum Likelihood, How Wide to Set the Bands, Residuals from Statistical Factors, Neutralising Against Factors, Combining Signals, Alpha Decay and the Holding Period, Smoothing Against Turnover, Fama and MacBeth, The Transfer Coefficient, Top Minus Bottom, Capacity Under Square-Root Impact, Johansen for a Pair, Covariance from Asynchronous Trades, The Epps Effect, The No-Trade Band |
| **Portfolio Optimisation** | Who Carries the Risk, The Tangency Portfolio, Two Funds Span the Frontier, Tracking Error and the Information Ratio, Equal Risk Contributions, Long-Only Mean–Variance by Active Set, Black–Litterman Posterior Returns, The No-Trade Band, Turnover Penalty and the Soft Threshold, Maximum Diversification, Hierarchical Risk Parity, Growth-Optimal Portfolios and Fractional Kelly, Estimation Error and the 1/N Benchmark, Minimising CVaR by Linear Programming, Robust Mean–Variance |
| **Market Making & Microstructure** | Microprice, The Market Maker's Ledger, Three Kinds of Spread, A Market on a Sum, Walking the Book, Quoting Against Informed Flow, Bidding Against the Owner, How Fast to Trade, Bid-Ask Bounce, Signing the Tape, The Queue Race, Limit Order Book, Selling Against the Clock, Quoting with Inventory |
| **Derivatives and Pricing** | Put–Call Parity Arbitrage, Replicating a Payoff with Calls, One Step, Two States, Is This Option Chain Arbitrage-Free?, Black–Scholes and the Greeks, Digitals as Tight Call Spreads, Options on Futures (Black-76), CRR Trees and Their Wobble, The American Put and Its Exercise Boundary, Implied Volatility That Never Fails, Delta, Gamma and Vega Neutral, Delta Hedging Along a Path, The 1/√N Law of Discrete Hedging, Risk-Neutral Densities from Call Prices, Variance Swaps from a Strip of Options, Forward Variance and the Term Structure, Down-and-Out by Reflection, The Option to Exchange (Margrabe), Quanto Options and the Drift Adjustment, Asian Options and a Geometric Control, Pathwise and Likelihood-Ratio Greeks, Longstaff–Schwartz from Given Paths, Crank–Nicolson for the Black–Scholes PDE, Dupire Local Volatility on a Grid, Heston by Fourier Inversion |
| **Algorithms for Research Code** | The Dropped Packet, Best Single Trade, Pairs That Net to a Target, Rolling Minimum, The k Largest, Running Median, As-Of Join, Reservoir Sampling, Merging Feeds, Overlapping Positions, Fast Recurrence, Sliding Median, Kendall's Tau, Longest Stable Window |
| **C++ for Low Latency** | Bit Tricks, Ring Buffer, Prices as Integer Ticks, Latency Histogram, Top of Book from Level Updates, Order-Rate Throttle, Order Slot Pool, Gap Recovery on a Sequenced Feed, Flat Hash Map for Order Ids, Matching Engine, Binary Feed Parser, Lock-Free SPSC Queue |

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
