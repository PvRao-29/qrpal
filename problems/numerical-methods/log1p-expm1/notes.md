### The idea
Nothing is wrong with `math.log` or `math.exp`. The damage is done before or after them: \(1 + x\) is rounded to
the nearest double, and for \(|x| < 10^{-5}\) that rounding destroys most of the digits of \(x\). Equally,
\(e^x - 1\) subtracts two numbers that agree in their leading digits. The fix does not need a Taylor series: the
rounded value \(u = \mathrm{fl}(1 + x)\) is itself known exactly, and so is \(u - 1\).

### Derivation
**log1p.** Let \(u = \mathrm{fl}(1 + x)\) and \(x' = u - 1\), which is computed exactly (Sterbenz: the subtraction of
two doubles within a factor 2 of each other is exact). Then \(\ln u = \ln(1 + x')\) is the logarithm of the
**right** function at a slightly wrong point. The ratio \(g(t) = \ln(1 + t)/t\) is smooth with \(g(0) = 1\) and
\(g'(0) = -\tfrac12\), so moving from \(x'\) to \(x\), which differ by at most an ulp of 1, changes \(g\) by a
relative \(10^{-16}\). Hence

$$\ln(1 + x) = x\,g(x) \approx x\,g(x') = \ln(u)\,\frac{x}{u - 1}.$$

If \(u = 1\), then \(|x| < 2^{-53}\) and \(\ln(1 + x) = x - x^2/2 + \dots\) equals \(x\) to double precision.

**expm1.** The same argument with \(h(t) = (e^t - 1)/t\): let \(u = \mathrm{fl}(e^x)\) and \(t = \ln u\), then
\(e^x - 1 \approx (u - 1)\,x/\ln u\). If \(u = 1\) return \(x\); if \(u - 1 = -1\) (\(x < -37\)) return \(-1\).

**Compound return.** \((1 + r)^n - 1 = e^{n \ln(1 + r)} - 1 = \text{expm1}(n\,\text{log1p}(r))\). The quantity
\(n \ln(1 + r)\) is small and carried with full relative precision; it never meets the 1 until the very end, where
expm1 handles it.

### Sanity checks
- \(\ln(1 + 10^{-10}) = 10^{-10} - 5 \times 10^{-21} + \dots\); `math.log(1 + 1e-10)` returns \(1.00000008 \times
  10^{-10}\), wrong by \(8 \times 10^{-8}\) relative. The digits lost are about \(\log_{10}(1/|x|)\).
- For \(|x| \ge 1\) the trick is harmless: \(u - 1\) is then close to \(x\) and the correction factor is about 1.
- One basis point a day for 252 days: \(1.0001^{252} - 1 = 0.025518\ldots\); the naive form is fine here (only four
  digits are lost). At \(10^{-12}\) a day the naive form has lost everything past the third digit.

### Usual mistakes
- A Taylor series with a hand-tuned switch-over point (\(x - x^2/2 + x^3/3\) for \(|x| < 10^{-4}\), say). It works if
  you take enough terms, but every cut-off is a place to be wrong by one term, and the trick above needs none.
- `math.log(1 + x)` for a log return of a tick-level price change, or `math.exp(x) - 1` for a simple return from a
  log return.
- `(1 + r) ** n - 1` for compounding a tiny rate. Python's `**` is accurate, but \(1 + r\) has already been
  rounded.
- Thinking `x == 0` is the only special case: \(1 + 10^{-17}\) is also exactly 1.

### Follow-ups an interviewer asks next
- Where else does this appear? (Computing \(\log(1 - p)\) for a tiny probability: `log1p(-p)`. The variance of a
  return from \(E[R^2] - E[R]^2\). Anything of the form "1 plus a small number".)
- Compute \(\log(1 - e^{-a})\) accurately for all \(a > 0\)? (Use `log(-expm1(-a))` for \(a < \ln 2\) and
  `log1p(-exp(-a))` above: each form is accurate where the other is not.)
- How many digits does \(\sqrt{1 + x} - 1\) lose, and how do you fix it? (About \(\log_{10}(1/|x|)\); rewrite it as
  \(x / (\sqrt{1 + x} + 1)\).)
