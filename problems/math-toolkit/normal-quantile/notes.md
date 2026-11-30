### The idea
The mathematics is two lines. The problem is entirely about where floating-point numbers can hold a small
quantity and where they cannot. Near 0 a double has about 16 significant digits *of the small number itself*.
Near 1 it has 16 digits in total, so anything smaller than \(10^{-16}\) added to 1 simply vanishes. A tail
probability must therefore always be stored as the tail, never as "one minus the tail", and it must never be
*produced* by subtracting two numbers of ordinary size.

### Derivation
**CDF.** On paper \(\Phi(x) = \tfrac12\left[1 + \text{erf}\!\left(\tfrac{x}{\sqrt2}\right)\right] =
\tfrac12\,\text{erfc}\!\left(-\tfrac{x}{\sqrt2}\right)\). In floating point they differ. At \(x = -10\),
\(\text{erf} = -1 + 1.5 \times 10^{-23}\), which is stored as exactly \(-1\), so the first form returns 0. `erfc`
computes the small number directly and returns \(7.62 \times 10^{-24}\) with full relative precision. Use the
`erfc` form for every \(x\): for \(x > 0\) the answer is near 1, where nothing small needs to survive.

**Quantile, lower half.** \(\Phi\) is continuous and strictly increasing, so for \(p \le \tfrac12\) the equation
\(\Phi(z) = p\) has exactly one root, in \([-40, 0]\) (\(\Phi(-40)\) underflows to 0). Bisection keeps
\(\Phi(\text{lo}) < p \le \Phi(\text{hi})\) and halves the bracket; 49 halvings take its width from 40 to below
\(10^{-13}\). Because the CDF is relatively accurate in the lower tail, so is the root.

**Quantile, upper half.** Solving \(\Phi(z) = p\) directly for \(p\) near 1 cannot work. Doubles just below 1 are
\(1.1 \times 10^{-16}\) apart, so the computed \(\Phi(z)\) is a staircase there. Near \(z = 7\) the density is
\(7 \times 10^{-12}\), so each stair is \(1.1 \times 10^{-16} / 7 \times 10^{-12} \approx 1.5 \times 10^{-5}\) wide
in \(z\): no root-finder can do better than five decimals. Use symmetry instead:

$$\Phi^{-1}(p) = -\,\Phi^{-1}(1 - p) \qquad (p > \tfrac12).$$

The subtraction \(1 - p\) is **exact** in floating point when \(\tfrac12 \le p \le 1\) (Sterbenz's lemma: \(a - b\)
is exact whenever \(b/2 \le a \le 2b\)). So nothing is lost, and the lower-tail solver does the rest.

**Two-sided z.** \(P(|Z| \le z) = c\) means each tail holds \((1 - c)/2\), so \(z = -\Phi^{-1}\!\big(\tfrac{1-c}{2}\big)\).
The equivalent \(\Phi^{-1}\!\big(\tfrac{1+c}{2}\big)\) has to round \(1 + c\) first; for \(c = 1 - 10^{-12}\) that
rounding changes the tail by one part in \(10^4\) and the answer by \(1.5 \times 10^{-5}\).

**Within \(k\).** \(P(|Z| \le k) = \Phi(k) - \Phi(-k) = \text{erf}\!\left(\tfrac{k}{\sqrt2}\right)\). Call `erf`
directly. \(2\Phi(k) - 1\) subtracts two numbers near 1 and has only about 8 correct digits at \(k = 10^{-8}\).

### Sanity checks
- 68.27%, 95.45%, 99.73% within 1, 2, 3 sigma; \(z = 1.645, 1.960, 2.326, 2.576\) for 95%, 97.5%, 99%, 99.5%.
- Far tail: \(\Phi(-t) \approx \varphi(t)/t\). At \(t = 10\) this gives \(7.69 \times 10^{-24}\), 1% above the truth
  (the relative error is about \(1/t^2\)). Inverting it: \(z \approx -\sqrt{-2\ln p}\), which is \(-7.43\) for
  \(p = 10^{-12}\) against the true \(-7.03\). Right order, useful as a starting point.
- A two-sided "five sigma" p-value is \(5.7 \times 10^{-7}\); six sigma is \(2 \times 10^{-9}\).

### Usual mistakes
- \(\tfrac12(1 + \text{erf})\) for the CDF. It has lost 7 digits by \(x = -6\) and is rounding noise, then exactly
  0, below about \(-8.3\). Python's own `statistics.NormalDist().cdf(-10)` returns 0.0 for this reason.
- Computing an upper-tail p-value as \(1 - \Phi(x)\). Use \(\Phi(-x)\).
- Root-finding on \(\Phi(z) - p\) for \(p\) near 1, as described above.
- Stopping when \(|\Phi(z) - p| < 10^{-9}\). For \(p = 10^{-12}\) every \(z < -6\) satisfies that. Stop on the
  width of the bracket or the size of the step in \(z\).
- Plain Newton from \(z = 0\) in the far tail. It converges, but each step only moves about \(1/|z|\): 50 steps
  for \(p = 10^{-20}\).
- A rational approximation recalled from a handbook: the short ones are good to 3 or 4 decimals, not 9.

### Follow-ups an interviewer asks next
- A faster solver? (Newton on the log scale: solve \(\ln\Phi(z) = \ln p\) from \(z_0 = -\sqrt{-2\ln p}\), with
  step \(-\,\Phi(z)\,[\ln\Phi(z) - \ln p]/\varphi(z)\). \(\ln\Phi\) is concave and \(z_0\) lies left of the root, so
  the iterates rise monotonically; six steps or fewer reach \(10^{-12}\) for every \(p \le \tfrac12\).)
- How do libraries do it? (A rational approximation per region, accurate to about 16 digits: Wichura's AS 241,
  which is what `statistics.NormalDist.inv_cdf` uses.)
- You run 1000 tests and want a 5% family-wise error rate. What two-sided z threshold? (Bonferroni:
  `two_sided_z(1 - 0.05/1000)` \(= 4.06\).)
- How would you sample a normal from a uniform? (\(\Phi^{-1}(U)\). Accuracy in both tails matters here too,
  because the extreme draws are the ones that drive risk estimates.)
