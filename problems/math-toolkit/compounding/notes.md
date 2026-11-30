### The idea
Growth factors multiply. Take logarithms and they add. Compounding, \(e\), doubling times, log returns and
volatility drag are all the same fact looked at from different sides.

### Derivation
**Effective rate.** Each of the \(m\) periods multiplies the balance by \(1 + \text{apr}/m\), so a year multiplies
it by \((1 + \text{apr}/m)^m\) and the effective rate is \((1 + \text{apr}/m)^m - 1\).

**The limit.** Take logs: \(m \ln(1 + \text{apr}/m)\). For small \(u\), \(\ln(1+u) \approx u\), so this tends to
\(\text{apr}\), and

$$\lim_{m\to\infty}\left(1 + \frac{\text{apr}}{m}\right)^m = e^{\text{apr}}.$$

The continuous rate is \(e^{\text{apr}} - 1\). This limit is the definition of \(e\) (take \(\text{apr} = 1\)).

**Doubling.** \(e^{rt} = 2\) gives \(t = \ln 2 / r \approx 0.693 / r\). With annual compounding the exact answer is
\(\ln 2/\ln(1+r)\), and since \(\ln(1+r) \approx r - r^2/2\) this is close to \(72/(100r)\) for rates near 8%:
the **rule of 72**. (72 instead of 69.3 absorbs the \(r^2/2\) and has many divisors.)

**Log returns.** \(\ell = \ln(1 + R)\). Over several periods the growth factors multiply,

$$1 + R_{\text{total}} = \prod_i (1 + R_i) \quad\Longleftrightarrow\quad \ell_{\text{total}} = \sum_i \ell_i,$$

so log returns add across **time**. Simple returns add across **assets**: a portfolio's simple return is the
weighted average of its holdings' simple returns, which is false for log returns.

**Up then down.** \((1+x)(1-x) - 1 = -x^2\). Always a loss, and second order in \(x\).

### Sanity checks
- 12% compounded monthly is 12.68%; continuously, 12.75%. More frequent compounding helps, but with a ceiling.
- At 7% money doubles in about 10 years (\(72/7 \approx 10.3\) with annual compounding; 9.9 continuously).
- For small returns \(\ell \approx R - R^2/2\): the log return is always a little below the simple return.
- Up 50% then down 50% leaves 0.75. To recover from a loss of \(x\) you need a gain of \(x/(1-x)\).

### Usual mistakes
- Adding simple returns over time: \(+10\%\) twice is \(+21\%\), not \(+20\%\).
- Averaging log returns across assets to get a portfolio return.
- Confusing the quoted rate with the effective one, or using \((1 + \text{apr})^m\).
- Using 72 in a formula that needs to be exact. It is a mental shortcut.

### Follow-ups an interviewer asks next
- A stock goes up and down by \(x\) with equal probability each day. Expected log growth per day?
  (\(\tfrac12\ln(1 - x^2) \approx -x^2/2\): **volatility drag**. The arithmetic mean return is 0, the geometric mean is negative.)
- Relation between arithmetic and geometric mean returns? (Geometric \(\approx\) arithmetic \(- \sigma^2/2\).)
- Annualise a daily log-return volatility? (Multiply by \(\sqrt{252}\) if daily returns are uncorrelated: variances add.)
- Tripling time at rate \(r\)? (\(\ln 3 / r \approx 1.1/r\), the "rule of 110".)
