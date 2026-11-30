### The idea
VaR is a quantile of the loss distribution and CVaR is the mean of the tail beyond it. On data, a quantile is an
order statistic, so the whole job is sorting the losses and counting to the right position. Under a normal
model both numbers are the mean plus a multiple of the standard deviation.

### Derivation
**Historical.** With sorted losses \(\ell_{(1)} \le \dots \le \ell_{(n)}\), the empirical probability of a loss
larger than \(\ell_{(k)}\) is at most \((n - k)/n\). Requiring \((n - k)/n \le 1 - \alpha\) gives \(k \ge \alpha n\), and
the smallest such threshold is

$$\text{VaR}_\alpha = \ell_{(k)}, \quad k = \lceil \alpha n \rceil, \qquad \text{CVaR}_\alpha = \frac{1}{n - k + 1}\sum_{j=k}^{n} \ell_{(j)}.$$

**Normal.** If \(r \sim N(\mu, \sigma^2)\) the loss is \(-\mu + \sigma Z\) with \(Z\) standard normal, and
\(P(Z > z) = 1 - \alpha\) for \(z = \Phi^{-1}(\alpha)\):

$$\text{VaR}_\alpha = z\sigma - \mu.$$

For the tail mean use \(\varphi'(x) = -x\varphi(x)\), so \(\int_z^\infty x\varphi(x)\,dx = \varphi(z)\):

$$E[Z \mid Z \ge z] = \frac{\varphi(z)}{1 - \alpha}, \qquad \text{CVaR}_\alpha = \sigma\,\frac{\varphi(z)}{1 - \alpha} - \mu.$$

### Sanity checks
- Standard normal: VaR 1.645 and CVaR 2.063 at 95%; 2.326 and 2.665 at 99%. The 97.5% CVaR (2.338) is almost
  the 99% VaR, which is why regulators could swap one for the other. At \(\alpha = 0.5\): \(\sqrt{2/\pi} \approx 0.798\).
- **VaR is blind beyond the threshold.** The mild and wild books in the tests have the same 90% VaR (0.05);
  their CVaRs are 0.055 and 0.325.
- **VaR is not subadditive.** Each bond alone has a 90% VaR of \(-0.01\) (a gain), because it defaults in only
  2 of 20 scenarios. Together they default in 4 of 20 and the VaR is \(+0.09\): diversifying made the "risk"
  larger. CVaR does not do this: \(0.09 \le 0.063 + 0.063\). A coherent risk measure is monotone, scales with
  position size, shifts with added cash, and is subadditive; CVaR satisfies all four, VaR fails the last.
- **Fat tails.** A Student-t with 4 degrees of freedom, scaled to unit variance, has a 95% quantile of 1.51
  (below the normal 1.645), a 99% quantile of 2.65 (normal 2.33) and a 99.9% quantile of 5.07 (normal 3.09). A
  normal VaR is fine in the middle and badly wrong far out, exactly where it is used.

### Usual mistakes
- The sign: reporting the 5th percentile return (\(-0.05\)) instead of the loss (0.05).
- Off by one in the order statistic (`sorted_losses[k]`), or `floor` instead of `ceil`.
- Interpolating between order statistics as a library percentile function does: a different, equally valid
  convention, but not the one asked for.
- Averaging the losses strictly beyond the VaR, or forgetting to divide by the tail probability in the normal
  formula (\(\sigma\varphi(z)\) alone).
- Scaling a one-day VaR by \(\sqrt{10}\) for ten days while keeping the mean term unscaled, or when returns are
  autocorrelated.

### Follow-ups an interviewer asks next
- How many observations sit in the tail of a 99% one-day VaR from a year of data? (Two or three. The estimate
  is the third-worst day; its standard error is enormous.)
- How would you backtest a VaR model? (Count exceptions: at 99% over 250 days expect 2.5; the count is
  binomial, so 6 or more happens with probability about 4% if the model is right.)
- Normal VaR of a portfolio? (\(z\sqrt{w^\top \Sigma w} - w^\top \mu\): the delta-normal method.)
- Why do desks still quote VaR? (It is easy to explain and to backtest by counting. CVaR needs the shape of
  the tail, which is exactly what the data say least about.)
