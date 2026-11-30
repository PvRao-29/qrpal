### The idea
The interval covers \(\mu\) exactly when the pivot \(T = \sqrt n(\bar x - \mu)/s\) lands in \([-z, z]\). For normal data
the pivot's law is known exactly (Student \(t_{n-1}\)), so the coverage is a number you can compute, not a
limit. Slutsky's theorem says this number tends to \(2\Phi(z) - 1\); it says nothing about how fast, and at small
\(n\) the heavier \(t\) tails cost a lot of coverage.

### Derivation
For normal data, \(\bar x\) and \(s^2\) are independent, \(\sqrt n(\bar x - \mu)/\sigma \sim N(0,1)\) and
\((n-1)s^2/\sigma^2 \sim \chi^2_{n-1}\), so \(T \sim t_{n-1}\) and

$$\text{coverage}(n, z) = P(|T_{n-1}| \le z).$$

**Computing it.** Substitute \(t = \sqrt\nu \tan u\): the density becomes proportional to \(\cos^{\nu-1}u\) on
\((-\pi/2, \pi/2)\), so with \(\theta = \arctan(z/\sqrt\nu)\)

$$P(|T_\nu| \le z) = \frac{\int_0^\theta \cos^{\nu-1}u\,du}{\int_0^{\pi/2}\cos^{\nu-1}u\,du}.$$

The reduction formula for \(\int\cos^k\) turns this into a finite sum of positive terms:
\(\nu = 1\): \(2\theta/\pi\); \(\nu = 2\): \(\sin\theta = z/\sqrt{2 + z^2}\); \(\nu\) even:
\(\sin\theta\,\big(1 + \tfrac12\cos^2\theta + \tfrac{1\cdot3}{2\cdot4}\cos^4\theta + \dots\big)\) up to \(\cos^{\nu-2}\);
\(\nu\) odd: \(\tfrac2\pi\big(\theta + \sin\theta\cos\theta\,(1 + \tfrac23\cos^2\theta + \tfrac{2\cdot4}{3\cdot5}\cos^4\theta + \dots)\big)\) up
to \(\cos^{\nu-2}\). Cost \(O(\nu)\). (The regularised incomplete beta function is the general-\(\nu\) route.)

**Inverting it.** Coverage rises from 0 to 1 in \(c\); Newton with the density as derivative, kept inside a
bisection bracket, converges in a handful of steps. Coverage also rises with \(n\), so the smallest \(n\) is a
bisection over \(n\).

**How fast it converges.** \(P(T_\nu \le z) \approx \Phi(z) - \varphi(z)\frac{z^3 + z}{4\nu}\), so the two-sided shortfall is
about \(\varphi(z)(z^3 + z)/(2\nu)\), roughly \(0.28/\nu\) at \(z = 1.96\).

### Sanity checks
- \(n = 2\): \(\tfrac2\pi\arctan 1.96 = 0.70\). \(n = 10\): 0.918. \(n = 30\): 0.940.
- \(t_{0.975}\) critical values: 12.71 (\(\nu = 1\)), 4.30 (\(\nu = 2\)), 2.26 (\(\nu = 9\)), 2.04 (\(\nu = 30\)), 1.96 in the limit.
- \(1.96\) is slightly *more* than the 97.5% normal quantile (1.95996), so its limit coverage is 0.9500042, and
  it reaches a full 95% only at \(n = 65{,}871\).

### Usual mistakes
- Simulating: a million draws give the coverage to about \(\pm 0.0004\), nowhere near the tolerance.
- Using \(n\) degrees of freedom instead of \(n - 1\).
- Summing the series for \(\cos\theta\) through `math.cos(math.atan(...))`: fine, but forming \(\sin\theta = z/\sqrt{\nu + z^2}\)
  and \(\cos^2\theta = \nu/(\nu + z^2)\) directly avoids the round trip.
- Linear search over \(n\) with an \(O(n)\) evaluation: quadratic in an answer of \(6.6 \times 10^4\).

### Follow-ups an interviewer asks next
- *What if returns are fat-tailed but symmetric?* The two-sided \(t\) interval is fairly robust; the bigger
  problem is skewness, which biases one-sided coverage at order \(1/\sqrt n\).
- *Why do we use \(t\) critical values even for non-normal data?* At moderate \(n\) they are a better finite-sample
  approximation than \(z\), and asymptotically they agree.
- *Where else does Slutsky appear?* Every "estimated standard error" in a test statistic: regression
  \(t\)-stats, the Sharpe ratio's standard error, HAC-corrected statistics.
- *How would you get a reliable interval for skewed data at small \(n\)?* A bootstrap-\(t\) or BCa interval, which
  are second-order accurate.
