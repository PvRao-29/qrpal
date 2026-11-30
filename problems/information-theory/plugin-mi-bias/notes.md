### The idea
Entropy is a concave function of the frequencies, so by Jensen the plug-in estimate is biased downward: sampling
noise makes frequencies look less uniform than the truth. Mutual information is a difference of entropies, and the
joint entropy (more cells, fewer counts each) is biased down the most, so the plug-in MI is biased **up**. The bias
is computable exactly because \(\hat H\) is a sum of functions of single counts.

### Derivation
**Exact expectation.** \(E[\hat H] = -\sum_i E\big[\tfrac{c_i}{n}\ln\tfrac{c_i}{n}\big]\) and each \(c_i \sim \text{Binomial}(n, p_i)\), so
$$E[\hat H] = -\sum_i \sum_{c=1}^{n} \binom{n}{c}p_i^c(1 - p_i)^{n-c}\,\frac{c}{n}\ln\frac{c}{n}.$$
Compute the binomial probabilities by the recurrence \(P(c) = P(c-1)\,\frac{n - c + 1}{c}\,\frac{p}{1-p}\) in log space, from
\(\ln P(0) = n\,\operatorname{log1p}(-p)\). For MI, the row sums are multinomial with the row probabilities (likewise columns),
so \(E[\hat I] = E\hat H(X) + E\hat H(Y) - E\hat H(X,Y)\), three sums of this kind. Total cost \(O(n(r + s + rs))\).

**Miller-Madow.** Expand \(f(x) = -x\ln x\) around \(p_i\): \(E f(\hat p_i) \approx f(p_i) + \tfrac12 f''(p_i)\operatorname{Var}\hat p_i
= f(p_i) - \frac{1}{2p_i}\cdot\frac{p_i(1-p_i)}{n}\). Summing over the \(K\) symbols with \(p_i > 0\):
\(E[\hat H] \approx H - \frac{K - 1}{2n}\). Replacing \(K\) by the number seen gives the correction; its exact mean uses
\(E[\hat K] = \sum_i \big(1 - (1 - p_i)^n\big)\).

**MI under independence.** The corrections combine to \(\frac{(rs - 1) - (r - 1) - (s - 1)}{2n} = \frac{(r-1)(s-1)}{2n}\). In
fact \(2n\hat I\) is the G statistic of the likelihood-ratio test of independence, asymptotically \(\chi^2_{(r-1)(s-1)}\)
under the null, whose mean is \((r-1)(s-1)\).

### Sanity checks
- \(n = 1\): \(\hat H = 0\). \(n = 2\): \(E[\hat H] = \ln 2\,(1 - \sum p_i^2)\).
- 20 equally likely symbols, 10 draws: \(E[\hat H] = 2.01\) against \(\ln 20 = 3.00\); Miller-Madow reaches 2.37. With
  fewer draws than symbols the leading-order correction is far from enough (the unseen symbols carry the bias).
- Independent 4 x 4 table, 50 pairs: \(E[\hat I] = 0.103\) nats against the asymptotic \(9/100 = 0.09\).

### Usual mistakes
- Enumerating the multinomial: \(\binom{n + m - 1}{m - 1}\) outcomes.
- Computing \(\binom{n}{c}p^c(1-p)^{n-c}\) in doubles at \(n = 10^4\): overflow times underflow.
- Using the number of symbols in the alphabet instead of the number observed in `miller_madow`.
- Reading a positive plug-in MI as evidence of dependence without comparing it with \((r-1)(s-1)/(2n)\), or with a
  permutation null.

### Follow-ups an interviewer asks next
- *How would you test that a signal carries information?* Use \(2n\hat I \sim \chi^2_{(r-1)(s-1)}\), or shuffle one
  series to build the null distribution of \(\hat I\) (and keep the dependence structure in time if there is one).
- *How should you choose the number of bins?* More bins raise the bias like \((r-1)(s-1)/(2n)\) while capturing more
  structure; keep the expected count per cell large, or use equal-frequency bins.
- *Better estimators?* Bias-corrected ones (jackknife, NSB, Chao-Shen for unseen species) and, for continuous data,
  nearest-neighbour estimators that avoid binning.
