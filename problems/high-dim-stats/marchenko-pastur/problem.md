---
title: How Big Can Noise Eigenvalues Get?
difficulty: Easy
order: 1
minutes: 15
tags: marchenko-pastur, random matrix theory, eigenvalues, numerical integration
refs: Max Dama on Automated Trading, §6.2 (cleaning a sample covariance through its eigenvalues); Marčenko and Pastur, "Distribution of eigenvalues for some sets of random matrices", Math. USSR-Sbornik 1 (1967); Laloux, Cizeau, Bouchaud and Potters, "Noise dressing of financial correlation matrices", Phys. Rev. Lett. 83 (1999)
---
You estimate a covariance matrix from \(T\) days of returns on \(N\) assets. Suppose the assets are in fact
**independent**, each with the same variance \(\sigma^2\), and the sample covariance is
\(S = \frac1T X^\top X\) (returns of mean zero, \(X\) is \(T \times N\)). The true covariance is \(\sigma^2 I\),
so every true eigenvalue is \(\sigma^2\). The sample eigenvalues are not: they spread out, and some look like
"factors".

When \(N\) and \(T\) are both large with ratio \(y = N/T\), the histogram of the \(N\) eigenvalues of \(S\)
settles on the **Marchenko–Pastur law**. Its continuous part lives on \([a, b]\) with

$$a = \sigma^2 (1 - \sqrt{y})^2, \qquad b = \sigma^2 (1 + \sqrt{y})^2, \qquad f(x) = \frac{\sqrt{(b - x)(x - a)}}{2\pi\sigma^2\, y\, x} \quad (a \le x \le b).$$

When \(y > 1\) there are more assets than days, \(S\) has rank \(T < N\), and the law also puts an atom of mass
\(1 - 1/y\) at zero; the continuous part then has total mass \(1/y\). When \(y \le 1\) it has mass 1.

Write:

```
mp_edges(ratio: float, sigma2: float) -> list                         # [a, b]
mp_fraction_above(ratio: float, sigma2: float, threshold: float) -> float
```

`mp_fraction_above` is the limiting fraction of the \(N\) eigenvalues **strictly above** `threshold`: the
integral of \(f\) from the threshold to \(b\). Either derive a closed form or integrate numerically; if you
integrate, note that \(f\) has square-root behaviour at both edges, and near \(x = 0\) when \(y\) is close to 1,
so a plain Simpson rule on \([a, b]\) will not reach the tolerance. A substitution that turns
\(\sqrt{(b - x)(x - a)}\) into something smooth fixes that.

### Example
```
mp_edges(0.25, 1.0)                 -> [0.25, 2.25]       # 4 days per asset: eigenvalues from 0.25 to 2.25
mp_edges(1.0, 1.0)                  -> [0.0, 4.0]
mp_fraction_above(1.0, 1.0, 2.0)    -> 0.1816901          # = 1/2 - 1/pi
mp_fraction_above(0.25, 1.0, 3.0)   -> 0.0
mp_fraction_above(4.0, 1.0, 0.5)    -> 0.25               # only the continuous part, mass 1/y, lies above 0.5
mp_fraction_above(0.2, 1.0, 1.5)    -> 0.1677162          # 100 assets, 500 days
```

With 100 independent assets and 500 days, about 17% of the sample eigenvalues exceed 1.5 times the true
variance, and the largest is near \(2.09\sigma^2\). None of it is structure.

### Follow-up: where to put the line
Invert the tail: return the level \(t\) at which a given fraction of the eigenvalues lies above,
\(\texttt{mp\_fraction\_above}(y, \sigma^2, t) = \texttt{fraction}\), with \(a \le t \le b\).

```
mp_quantile_above(ratio: float, sigma2: float, fraction: float) -> float
```

Return `None` unless \(0 < \texttt{fraction} < \) the mass of the continuous part (1, or \(1/y\) when \(y > 1\)).

```
mp_quantile_above(1.0, 1.0, 0.1816901138162093)   -> 2.0
mp_quantile_above(4.0, 1.0, 0.25)                 -> None
```

### Constraints
- \(10^{-4} \le y \le 50\) and \(0.0001 \le \sigma^2 \le 10\); `threshold` \(\ge 0\). The cases \(y = 1\) (the
  lower edge is 0) and \(y\) within \(10^{-3}\) of 1 are tested, as is \(y = 10^{-4}\) (a very narrow support).
- The edges are checked to a relative tolerance of \(10^{-9}\); fractions and quantiles to \(10^{-8}\) relative
  or \(10^{-10}\) absolute.

### What the interviewer is probing
- Do you know that sample eigenvalues of pure noise spread over a band whose width is set by \(N/T\), not by
  the noise level alone, and can you quote the edges?
- Can you integrate a density with square-root endpoints accurately, by a substitution or in closed form?
- Can you turn the law into a decision: how large must an eigenvalue be before you believe it is a factor?
