### The idea
Looking at the data \(K\) times and stopping at the first look where \(|Z| \ge c\) is one test whose rejection
region is "the path ever leaves the band". Under the null the running sum is a Gaussian random walk, so the
Type I error is a first-exit probability, and it can be computed exactly by carrying the density of the walk,
restricted to the paths that have not yet exited, from one look to the next: each step is a convolution with a
normal kernel, truncated to the next band. No simulation needed: a handful of one-dimensional integrals.

### Derivation
Let \(S_k\) be the sum after \(n_k\) observations, so \(S_{k+1} = S_k + D\), \(D \sim N(0, n_{k+1} - n_k)\). Rejection at
look \(k\) means \(|S_k| \ge B_k = b_k\sqrt{n_k}\). With \(f_k\) the density of \(S_k\) on the event "no rejection yet",

$$f_1(x) = \frac{\varphi(x/\sqrt{n_1})}{\sqrt{n_1}}, \qquad f_{k+1}(y) = \int_{-B_k}^{B_k} f_k(x)\,\frac{\varphi\big((y - x)/s_k\big)}{s_k}\,dx, \quad s_k = \sqrt{n_{k+1} - n_k}.$$

The first crossing at look \(k+1\) has probability \(\int f_k(x)\big[Q\big(\tfrac{B_{k+1} - x}{s_k}\big) + Q\big(\tfrac{B_{k+1} + x}{s_k}\big)\big]dx\);
the Type I error is \(2Q(b_1)\) plus the sum of these. Use a Gauss-Legendre rule on each band (or Simpson on
a fine grid): the integrands are smooth inside the band. Only the ratios \(n_k/n_K\) matter.

**Constants.** Pocock: \(b_k = c\) at \(K\) equally spaced looks; O'Brien-Fleming: \(b_k = C\sqrt{K/k}\), very strict early
and close to the fixed-sample value at the end. Both are roots of "Type I error = \(\alpha\)" in one variable, which
decreases, so bisection or a secant method works.

### Sanity checks
- Testing at 1.96 after each of 2, 3, 4, 5, 10, 20 equal batches: 8.3%, 10.7%, 12.6%, 14.2%, 19.3%, 24.8%. It keeps
  growing: with unlimited looks the law of the iterated logarithm says the walk eventually crosses any fixed \(z\),
  so the Type I error tends to 1.
- Pocock constants at \(\alpha = 5\%\): 2.178 (2 looks), 2.289, 2.361, 2.413 (5 looks). O'Brien-Fleming: 1.977, 2.004,
  2.024, 2.040: its last look is almost a plain 5% test.
- Two looks at \(n\) and \(2n\): the statistics have correlation \(\sqrt{1/2}\), which is why the error is 8.3%, not
  \(1 - 0.95^2 = 9.75\%\).

### Usual mistakes
- Treating the looks as independent tests (\(1 - (1 - \alpha)^K\)): the statistics are strongly correlated.
- Simulating: the answer is wanted to six digits, and small error rates need millions of paths.
- Forgetting that a path rejected at look \(k\) must be removed before propagating to look \(k + 1\).
- Using \(\sqrt{n_{k+1}}\) instead of \(\sqrt{n_{k+1} - n_k}\) for the increment's spread.
- Computing \(1 - P(\text{never reject})\) with a crude grid when the answer is \(10^{-4}\).

### Follow-ups an interviewer asks next
- *What does this mean for a backtest or an A/B test you check daily?* Stopping when it "looks significant" inflates
  the false-positive rate several-fold; either fix the horizon, use a group-sequential boundary, or use an
  always-valid method (SPRT, mixture martingales).
- *Pocock or O'Brien-Fleming?* Pocock stops early more often but needs a larger maximum sample and a stricter final
  test; O'Brien-Fleming barely spends \(\alpha\) early and keeps the final analysis almost unchanged.
- *What if the looks are not planned in advance?* Use an alpha-spending function (Lan-DeMets), which spends
  \(\alpha\) by information time, so the boundary is computed at whatever looks occur.
- *Power?* The same recursion with a drift \(\delta\) per observation in the increments gives the probability of
  rejecting under the alternative.
