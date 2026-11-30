### The idea
Picking the best of \(N\) backtests is taking a maximum, and the maximum of \(N\) noisy numbers is biased upwards
even when every one of them is centred on zero. The size of that bias is an order-statistics calculation.

### Derivation
With \(n\) independent tests at level \(\alpha\), \(P(\text{no false positive}) = (1-\alpha)^n\), so the family-wise
error rate is \(1 - (1-\alpha)^n\).

For i.i.d. standard normals, \(P(\max \le x) = \Phi(x)^n\), so the maximum has density
\(n\,\varphi(x)\,\Phi(x)^{n-1}\) and

$$E[M_n] = \int_{-\infty}^{\infty} x\, n\, \varphi(x)\, \Phi(x)^{n-1}\,dx = \int_0^\infty \big(1 - \Phi(x)^n - \Phi(-x)^n\big)\,dx.$$

Closed forms stop early: \(E[M_2] = 1/\sqrt{\pi}\) (it is \(E|Z_1 - Z_2|/2\)) and \(E[M_3] = 3/(2\sqrt{\pi})\).
Beyond that, integrate numerically: the integrand is smooth and negligible outside \([-10, 10]\), so a trapezoid or
Simpson rule with a step of 0.01 is accurate to many more digits than required.

Under the null the t-statistic \(\widehat{\text{SR}}\sqrt{\text{years}}\) is about \(N(0,1)\), so
\(\widehat{\text{SR}} \sim N(0, 1/\text{years})\) and the best of \(N\) has expected Sharpe \(E[M_N]/\sqrt{\text{years}}\).
\(E[M_N]\) is increasing, so the smallest \(N\) reaching a target comes from doubling, then bisection.

### Sanity checks
- \(E[M_n]\): 1.54 for 10, 2.51 for 100, 3.24 for 1,000, 3.85 for 10,000. It grows like \(\sqrt{2\ln n}\), but that
  formula overshoots by 21% at \(n = 100\) and still by 11% at \(n = 10{,}000\).
- 20 tests at 5% give a false positive 64% of the time.
- The best of 100 worthless strategies shows a Sharpe of 2.5 over one year and 1.1 over five. A Sharpe of 1 over
  five years takes only 49 tries; a Sharpe of 2 over one year takes 28.

### Usual mistakes
- Judging the selected backtest against \(t = 2\) as if it were the only one run.
- Using \(\sqrt{2 \ln n}\) as a number rather than as a growth rate, or truncating the integral at 5 or 6.
- Counting only the variations you remember. The honest \(N\) includes every parameter set, universe and filter
  tried, by anyone, on the same data.

### Follow-ups an interviewer asks next
- What if the trials are correlated? (The maximum is smaller: use an effective number of independent trials,
  estimated for example by clustering the strategies' returns.)
- What is the deflated Sharpe ratio? (The probabilistic Sharpe ratio is the probability that the true Sharpe
  exceeds a benchmark, given the estimate, the sample length, skewness and kurtosis. Deflating means setting that
  benchmark to the expected best Sharpe of \(N\) unskilled trials, which is this problem's `lucky_sharpe` with the
  cross-trial spread of Sharpe estimates in place of \(1/\sqrt{\text{years}}\).)
- What should the winner do out of sample? (If nothing has an edge, its expected Sharpe is zero: the whole
  in-sample figure was selection. In general, expect the in-sample number minus the selection bias.)
- What threshold keeps the family-wise rate at 5% over 100 tests? (Bonferroni: \(\alpha/N = 0.0005\), about
  \(z = 3.3\).)
