### The idea
A test is a choice of where to reject. Every outcome you add to the rejection region costs \(p_0(x)\) of your
size budget \(\alpha\) and buys \(p_1(x)\) of power. Maximising power under a budget is a fractional knapsack: buy the
outcomes with the best exchange rate \(p_1/p_0\) (the likelihood ratio) first, and when the next outcome does not
fit, buy a fraction of it, which means rejecting there with a probability. That is the Neyman-Pearson lemma.

### Derivation
For any test \(\varphi\) with size \(\le \alpha\) and the NP test \(\varphi^*\) (reject when \(p_1/p_0 > k\), randomise at
\(= k\), size exactly \(\alpha\)): \(\sum_x (\varphi^*(x) - \varphi(x))(p_1(x) - k\,p_0(x)) \ge 0\), because the first
factor is \(\ge 0\) exactly where the second is. Rearranged, power\((\varphi^*) -\) power\((\varphi) \ge k(\text{size}(\varphi^*) - \text{size}(\varphi)) \ge 0\).

**Binomial.** The ratio is \(\big(\frac{p_1(1-p_0)}{p_0(1-p_1)}\big)^x\big(\frac{1-p_1}{1-p_0}\big)^n\), increasing in \(x\) when
\(p_1 > p_0\). So reject for large \(x\): \(c\) is the smallest integer with \(P_0(X > c) \le \alpha\), and

$$\gamma = \frac{\alpha - P_0(X > c)}{P_0(X = c)}, \qquad \text{power} = P_1(X > c) + \gamma P_1(X = c).$$

The region does not depend on \(p_1\): the test is uniformly most powerful against every \(p_1 > p_0\).

### Sanity checks
- Identical hypotheses: every outcome has ratio 1, and power = size.
- Outcomes impossible under the null are free: with \(\alpha = 0\) you still get their \(p_1\) mass.
- Ten fair flips at 5%: \(P(X \ge 9) = 11/1024 \approx 1.07\%\) and \(P(X \ge 8) = 5.5\%\), so the best non-randomised test
  has size 1.07%; randomising at \(X = 8\) with \(\gamma = 0.893\) uses the full 5% and raises the power against
  \(p = 0.75\) from 0.24 to 0.50.

### Usual mistakes
- Sorting by \(p_1\) (or by \(p_1 - p_0\)) instead of by the ratio.
- Rejecting at outcomes with \(p_1 = 0\) to "use up" the size.
- Forgetting the randomisation and reporting the power of the conservative test.
- Summing binomial tails as \(1 -\) (lower tail): at a size of \(10^{-50}\) that is 0. Sum the upper tail directly,
  in logs.

### Follow-ups an interviewer asks next
- *Why do practitioners not randomise?* A coin flip deciding a scientific result looks absurd; instead they accept
  a conservative size, or report the p-value (mid-p values are a compromise).
- *What about \(p_1 < p_0\), or two-sided alternatives?* One-sided the other way: reject for small \(x\). Two-sided:
  no uniformly most powerful test exists; one restricts to unbiased tests.
- *How does this connect to likelihood ratio tests?* NP is for two simple hypotheses; the generalised LRT replaces
  each by its best-fitting member and relies on Wilks' theorem for the cut-off.
- *Where does the ratio ordering show up in trading?* Ranking signals by \(P(\text{data} \mid \text{edge})/P(\text{data} \mid \text{noise})\)
  for a fixed false-alarm rate is exactly this; ROC curves trace the NP power as \(\alpha\) varies.
