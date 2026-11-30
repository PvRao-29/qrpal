### The idea
The bootstrap mean is \(\frac1n\) times a sum of \(k\) **independent** block sums: \(k - 1\) full blocks and one
truncated block, each from a uniformly chosen start. Means and variances of independent sums add, so all you need
is the mean and variance of a window sum over the \(N\) possible starts, which prefix sums give in \(O(n)\).

### Derivation
With \(S_\ell(i) = x_i + \dots + x_{i+\ell-1}\), \(r = n - (k-1)b\), and the mean and population variance taken over the
\(N\) starts,
$$n\,\bar x^* = S_b(I_1) + \dots + S_b(I_{k-1}) + S_r(I_k),$$
$$E^*[\bar x^*] = \frac{(k-1)\,\overline{S_b} + \overline{S_r}}{n}, \qquad \mathrm{Var}^*[\bar x^*] = \frac{(k-1)\,\mathrm{var}(S_b) + \mathrm{var}(S_r)}{n^2}.$$
Do it on deviations \(d_t = x_t - \bar x\) (the variance does not change, the mean shifts by \(\bar x\)).

**Circular blocks and Bartlett.** On the circle each value is in exactly \(b\) blocks, so \(\overline{S_b} = b\bar x\) and
\(E^* = \bar x\). If \(b \mid n\), \(\mathrm{var}(S_b) = \frac1n\sum_i\big(\sum_{p<b} d_{i+p}\big)^2 = \sum_{p,q<b} c_{|p-q|} = b\sum_{|j|<b}(1 - |j|/b)\,c_j\),
with circular autocovariances \(c_j = \frac1n\sum_t d_t d_{(t+j) \bmod n}\). With \(k = n/b\):
$$n\,\mathrm{Var}^*[\bar x^*] = \sum_{|j|<b}\Big(1 - \frac{|j|}{b}\Big)c_j,$$
the Bartlett (Newey–West) long-run variance with bandwidth \(b\), up to the wrap-around in \(c_j\). The block length
is a bandwidth, and choosing it is the same bias-variance problem (optimal \(b \propto n^{1/3}\)).

### Sanity checks
- \(b = 1\): the i.i.d. bootstrap, \(\mathrm{Var}^* = \hat\sigma^2_n/n\) with the divisor-\(n\) variance (0.4 for 1..5).
- \(b = n\): one block, the original series, variance 0.
- \([0, 0, 1]\), \(b = 2\): the value 1 is only in block \((0, 1)\), as its second element. It reaches a bootstrap
  series only through the one full block (probability \(\tfrac12\)), never through the cut-off last block, so
  \(E^*[\bar x^*] = \tfrac12/3 = 1/6\), half of \(\bar x\).

### Usual mistakes
- Assuming \(E^*[\bar x^*] = \bar x\) for moving blocks. Bootstrap t-statistics should be centred at \(E^*[\bar x^*]\);
  centring at \(\bar x\) adds a bias of order \(b/n\).
- Forgetting the truncated last block, or using \(n/b\) blocks when \(b\) does not divide \(n\).
- Treating blocks as non-overlapping (\(N = n/b\)): that is a different bootstrap (Carlstein's), with fewer blocks.
- Computing \(\frac1N\sum S^2 - (\frac1N\sum S)^2\) on raw prices: at a level of \(10^6\) the two terms agree to 16
  digits and the variance vanishes into rounding.

### Follow-ups an interviewer asks next
- *Why does the i.i.d. bootstrap fail here?* It estimates \(\gamma_0/n\), not \(\Omega/n\): it ignores every
  autocovariance. Blocks keep the ones up to lag \(b\), with Bartlett weights.
- *How do you choose \(b\)?* Like a bandwidth: \(b \propto n^{1/3}\) with a constant that depends on the dependence
  (Politis–White give a plug-in rule), or by the stationary bootstrap, which randomises it.
- *What does the bootstrap give you that the HAC formula does not?* Whole distributions: percentiles of a Sharpe
  ratio or a drawdown, where no simple variance formula exists.
