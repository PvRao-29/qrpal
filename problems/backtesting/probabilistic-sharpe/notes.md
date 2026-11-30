### The idea
An estimated Sharpe ratio is a ratio of two noisy estimates, a mean and a standard deviation. Its sampling error
therefore depends on how each one wobbles and on whether they wobble together, and that last part is where
skewness comes in. Once the standard error is known, "is the true Sharpe above \(\text{SR}^*\)?" is a one-sided
z-test, and "how long a record do I need?" is the same equation solved for \(T\).

### Derivation
**Where the formula comes from** (the delta method). For \(T\) i.i.d. returns with mean \(\mu\), variance
\(\sigma^2\), skewness \(\gamma_3\), kurtosis \(\gamma_4\):

$$\operatorname{Var}(\hat\mu) = \frac{\sigma^2}{T}, \qquad \operatorname{Var}(\hat\sigma^2) = \frac{(\gamma_4 - 1)\,\sigma^4}{T}, \qquad \operatorname{Cov}(\hat\mu, \hat\sigma^2) = \frac{\gamma_3\,\sigma^3}{T}.$$

\(\text{SR} = \mu / \sqrt{\sigma^2}\) has partial derivatives \(1/\sigma\) and \(-\mu/(2\sigma^3)\). Combining,

$$\operatorname{Var}(\widehat{\text{SR}}) \approx \frac{1}{T}\Big(1 - \gamma_3\,\text{SR} + \frac{\gamma_4 - 1}{4}\,\text{SR}^2\Big).$$

The 1 is the noise in the mean, the \(\text{SR}^2\) term is the noise in the standard deviation, and the middle
term is their covariance. The version used here divides by \(T - 1\). With \(\gamma_3 = 0\), \(\gamma_4 = 3\) it is
\((1 + \text{SR}^2/2)/(T - 1)\).

**PSR.** \(\text{PSR}(\text{SR}^*) = \Phi\big((\widehat{\text{SR}} - \text{SR}^*)/\sigma_{\widehat{\text{SR}}}\big)\), with
\(\Phi(x) = \tfrac12\operatorname{erfc}(-x/\sqrt2)\).

**Minimum track record.** Set the z-score equal to \(z\) and solve for \(T\):

$$(\widehat{\text{SR}} - \text{SR}^*)\sqrt{T - 1} = z\sqrt{1 - \gamma_3\widehat{\text{SR}} + \tfrac{\gamma_4 - 1}{4}\widehat{\text{SR}}^2} \ \Longrightarrow\ T = 1 + \Big(1 - \gamma_3\widehat{\text{SR}} + \tfrac{\gamma_4 - 1}{4}\widehat{\text{SR}}^2\Big)\Big(\frac{z}{\widehat{\text{SR}} - \text{SR}^*}\Big)^2.$$

### Sanity checks
- **Why negative skew hurts.** With crash-prone returns, a sample that happens to contain no crash has a higher
  mean **and** a lower standard deviation: the two errors push the Sharpe ratio the same way. With positive
  skew they offset. The two 12-return tests have the same mean and standard deviation, so the same Sharpe ratio
  of 0.43; the one with a crash has a PSR of 0.81, its mirror image with a windfall 0.9999.
- **Simulation.** Over 100,000 simulated records of 250 returns with a per-period Sharpe of 0.1, the standard
  deviation of the estimates matches the formula to 0.1% for normal returns and to 1.7% for returns with
  skewness \(-2\) and kurtosis 9, where the normal-returns formula is 12% too small. With 1,000 returns the gap
  falls to 0.4%: the formula is asymptotic.
- **Size.** For small Sharpe ratios the error is about \(1/\sqrt{T}\) per period, or \(1/\sqrt{\text{years}}\)
  annualised. An annual Sharpe of 1 needs 2.7 years of daily data to clear zero at 95%. On monthly data with
  skewness \(-1.5\) and kurtosis 8 it needs 4.4 years instead of 2.9.

### Usual mistakes
- Feeding in an annualised Sharpe ratio. The formula is per period; an annual 1.0 on daily data is 0.063.
- Excess kurtosis where the formula wants kurtosis (a normal has 3), or the wrong sign on the skewness term.
- Mixing conventions: the Sharpe ratio uses the \(n - 1\) standard deviation, the shape moments divide by \(n\).
- Rounding the track record, or forgetting the \(+1\) that comes from \(T - 1\).
- Reading PSR as "the probability the strategy is good". It only accounts for sampling error in one stationary
  record. It knows nothing about how many strategies were tried before this one.
- Reading PSR as a posterior probability. It is \(1 - p\) for the one-sided test of "true Sharpe \(\le\)
  SR\(^*\)": a statement about how surprising the data would be, not about the parameter. Calling it
  \(P(\text{SR} > \text{SR}^* \mid \text{data})\) is a Bayesian reading with a flat prior.
- Trusting the standard error with autocorrelated returns. The formula assumes independence over time; positive
  autocorrelation (smoothed marks, overlapping positions) makes it too small and PSR too high.

### Follow-ups an interviewer asks next
- What is the deflated Sharpe ratio? (The same PSR with the benchmark raised from 0 to the Sharpe ratio the
  best of \(N\) skill-less trials would show: the expected maximum of \(N\) normals times the spread of the
  trials' Sharpe estimates, as in this topic's best-of-\(N\) problem, converted to per-period units.)
- Does sampling more often shorten the track record? (Hardly. The leading term is \((z/\text{SR})^2\) periods,
  which is the same number of years at any frequency. Only the skewness and kurtosis terms change.)
- What if returns are autocorrelated? (Both the Sharpe ratio and its error change; positive autocorrelation
  makes the naive error too small. Use a long-run variance estimate such as Newey-West.)
- Which strategies does this penalise most? (Short-volatility and carry profiles: high Sharpe, negative skew,
  fat tails, and usually a short record.)
