### The idea
Every \(I_t\) is uniform (the chain starts uniform and both moves preserve uniformity), so \(E^*[\bar x^*] = \bar x\)
exactly. Two resampled values \(j\) steps apart are related only if **no** new block started in between: then they
are \(x_i\) and \(x_{i+j}\) for a uniform \(i\), whose covariance is the circular autocovariance \(c_j\). After any
restart they are independent. So the covariance is just \((1-p)^j c_j\).

### Derivation
With \(q = 1 - p\), \(d_t = x_t - \bar x\) and \(c_j = \frac1n\sum_t d_t\,d_{(t+j) \bmod n}\),
$$\mathrm{Cov}^*(X^*_s, X^*_{s+j}) = q^j c_j, \qquad
\mathrm{Var}^*[\bar x^*] = \frac{1}{n^2}\sum_{s,t} q^{|t-s|}c_{|t-s|} = \frac1n\Big[c_0 + 2\sum_{j=1}^{n-1}\Big(1 - \frac jn\Big)q^j c_j\Big].$$
That is \(\frac1n\) times a kernel estimate of the long-run variance with weights \(q^j(1 - j/n)\).

**Follow-up.** For an AR(1), \(\sum_j q^{|j|}\phi^{|j|} = \frac{1+q\phi}{1-q\phi}\) and \(\sum_j\phi^{|j|} = \frac{1+\phi}{1-\phi}\), so
$$\text{ratio}(q) = \frac{1+q\phi}{1-q\phi}\cdot\frac{1-\phi}{1+\phi}.$$
Setting it to a target \(\rho\) and solving for \(q\phi\): \(q\phi = \frac{R-1}{R+1}\) with \(R = \rho\frac{1+\phi}{1-\phi}\). The
mean block length is \(1/p = 1/(1-q)\); simplify \(1 - q\) before computing it:
$$\frac1p = \frac{\phi\,\big(\rho(1+\phi) + 1 - \phi\big)}{(1-\phi)(1+\phi)(1-\rho)}.$$

### Sanity checks
- \(p = 1\): only \(c_0\) survives, the i.i.d. bootstrap, \(\hat\sigma^2_n/n\).
- \(p \to 0\): one block, a rotation of the original series, so \(\bar x^* = \bar x\) and the variance goes to 0. For a
  persistent series the variance first rises as the blocks lengthen, then falls back to 0 as one block takes over.
- \(\phi = 0.5\): single draws capture \(1/3\) of the long-run variance; blocks of mean length 2 capture \(5/9\).
  \(\phi = 0.9\), 95%: mean block about 180. Near a unit root the required length explodes like \(1/(1-\phi)^2\)
  times \(1/(1-\rho)\).

### Usual mistakes
- Using ordinary (non-circular) autocovariances: the index chain wraps around, so \(c_j\) must too.
- Forgetting that the covariance needs **no restart at all** in the \(j\) steps (probability \(q^j\)), not just "no
  restart at the last step".
- Simulating: with \(10^4\) bootstrap draws the Monte Carlo error is about 1.4% of the variance; the exact formula
  costs one pass over the lags.
- Solving the follow-up as \(1/(1 - q)\) after computing \(q\) from \(R\): when \(q\) is \(1 - 10^{-9}\) that subtraction
  keeps only seven digits.

### Follow-ups an interviewer asks next
- *Stationary versus moving-block bootstrap?* Same order of accuracy for the variance of the mean; the stationary
  one is less sensitive to the exact block length and its resampled series is stationary, but its kernel
  \(q^j\) decays smoothly where Bartlett is linear, which costs some efficiency.
- *How do you pick \(p\) in practice?* Plug-in rules estimate the needed persistence (Politis and White, 2004); the
  follow-up is the AR(1) version of that calculation.
- *What can go wrong with a bootstrap Sharpe ratio?* Too-short blocks understate its standard error exactly as
  computed here; volatility clustering needs blocks long enough to keep the clusters together.
