---
title: Exactly How Much James–Stein Saves
difficulty: Hard
order: 7
minutes: 45
tags: james-stein, noncentral chi-square, poisson mixture, mean squared error
refs: James and Stein, "Estimation with quadratic loss", Proc. Fourth Berkeley Symposium (1961); Stein, "Estimation of the mean of a multivariate normal distribution", Annals of Statistics 9 (1981)
---
Observe \(x \sim N(\theta, \sigma^2 I_p)\) and estimate \(\theta\) by James–Stein (see *Shrinking Many Means at
Once*):

$$\hat\theta_{JS} = \Big(1 - \frac{(p - 2)\sigma^2}{\lVert x\rVert^2}\Big)x .$$

Its **risk** \(R(\theta) = E\lVert\hat\theta_{JS} - \theta\rVert^2\) is below \(p\sigma^2\), the risk of \(x\), for
every \(\theta\). By how much? Return the exact risk as a function of \(p\), \(\lVert\theta\rVert\) and \(\sigma\)
(it depends on \(\theta\) only through its length; why?).

```
james_stein_risk(p: int, theta_norm: float, sigma: float) -> float
```

`sigma` is the standard deviation of each coordinate's noise, not the variance.

Simulation is far too inaccurate for the tolerance. You need two facts and to combine them:
1. **Stein's identity** turns the risk into \(p\sigma^2\) minus a multiple of \(E[1/\lVert x\rVert^2]\).
2. \(\lVert x\rVert^2/\sigma^2\) has a **noncentral chi-square** distribution with \(p\) degrees of freedom and
   noncentrality \(\lambda = \lVert\theta\rVert^2/\sigma^2\), which is a Poisson mixture of central chi-squares:
   given \(K \sim \text{Poisson}(\lambda/2)\), it is \(\chi^2_{p + 2K}\).

### Example
```
james_stein_risk(3, 0.0, 1.0)      -> 2.0           # from 3 to 2 at theta = 0
james_stein_risk(10, 0.0, 2.0)     -> 8.0           # 2 sigma^2, whatever p
james_stein_risk(3, 1.0, 1.0)      -> 2.275222
james_stein_risk(4, 1.0, 1.0)      -> 2.426123
james_stein_risk(10, 3.0, 1.0)     -> 5.985654
james_stein_risk(10, 1000.0, 1.0)  -> 9.999936      # far from the target: almost no gain, never a loss
```

### The catch
For large \(\lVert\theta\rVert/\sigma\) the Poisson weights \(e^{-\lambda/2}(\lambda/2)^k/k!\) underflow if you
start the sum at \(k = 0\): at \(\lVert\theta\rVert = 1000\sigma\), \(e^{-\lambda/2} = e^{-500000}\). The answer is
then close to \(p\sigma^2\), but not equal to it at the tolerance. Sum where the weights are.

### Follow-up: the positive part
The positive-part estimator \(\hat\theta_{JS+} = \max\big(0, 1 - (p-2)\sigma^2/\lVert x\rVert^2\big)x\) is better
still. Return its exact risk.

```
james_stein_plus_risk(p: int, theta_norm: float, sigma: float) -> float
```

```
james_stein_plus_risk(3, 0.0, 1.0)   -> 1.602504
james_stein_plus_risk(3, 1.0, 1.0)   -> 1.992431
james_stein_plus_risk(10, 3.0, 1.0)  -> 5.857352
```

Hint: the two estimators differ only on \(\{\lVert x\rVert^2 < (p - 2)\sigma^2\}\). On that event you need
\(E[x^\top\theta\; h(\lVert x\rVert^2)]\) for a function \(h\); there is an identity that writes it as
\(\lVert\theta\rVert^2\) times an expectation under \(p + 2\) degrees of freedom. The rest needs the central
chi-square cdf, the regularised incomplete gamma function, which you will have to compute yourself.

### Constraints
- \(3 \le p \le 200\); \(0 \le \lVert\theta\rVert \le 1000\,\sigma\); \(10^{-3} \le \sigma \le 10\).
- \(\theta = 0\), \(\lVert\theta\rVert\) tiny and huge relative to \(\sigma\), and \(p = 3\) and \(p = 200\) are tested.
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you derive the risk with Stein's identity rather than quote it, and reduce it to one expectation?
- Do you know the noncentral chi-square as a Poisson mixture, and can you sum the mixture without underflow?
- Can you read the answer: largest gain at \(\theta = 0\) (from \(p\sigma^2\) to \(2\sigma^2\)), a gain that fades
  like \((p-2)^2\sigma^4/\lVert\theta\rVert^2\), and never a loss?
