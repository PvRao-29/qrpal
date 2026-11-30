### The idea
Testing \(m\) hypotheses at level \(\alpha\) each lets through about \(m_0\alpha\) of the \(m_0\) true nulls.
You can either make every single test so strict that *no* false positive is likely (Bonferroni), or accept
some false positives as long as they are a small *share* of what you report (Benjamini-Hochberg).

### Derivation
**Bonferroni.** By the union bound,
\(P(\text{any false positive}) \le \sum_{\text{true nulls}} P(p_i \le \alpha/m) = m_0\,\alpha/m \le \alpha\).
Nothing was assumed about dependence.

**BH.** Suppose you reject everything with \(p \le t\). A true null has \(P(p \le t) = t\), so at most about
\(mt\) rejections are false, out of \(R(t) = \#\{p_i \le t\}\). The false-discovery share is therefore
estimated by \(mt/R(t)\). Use the most generous cut-off that keeps this estimate at or below \(q\). Cut-offs
only matter at the observed p-values, and at \(t = p_{(k)}\) there are \(k\) rejections:

$$\frac{m\,p_{(k)}}{k} \le q \quad\Longleftrightarrow\quad p_{(k)} \le \frac{k}{m}\,q .$$

"Most generous" is the **largest** such \(k\). With independent tests the procedure's false discovery rate
is exactly \(\frac{m_0}{m}q\).

**Adjusted values.** Hypothesis \((i)\) is rejected at level \(q\) as soon as some rank \(j \ge i\) passes,
i.e. \(q \ge m\,p_{(j)}/j\):

$$\tilde p_{(i)} = \min_{j \ge i} \frac{m\,p_{(j)}}{j},$$

a running minimum taken from the largest p-value downwards. The term \(j = m\) is \(p_{(m)} \le 1\), so no
cap is needed.

### Sanity checks
- 100 worthless signals at 5%: 5 pass on average, and at least one passes with probability
  \(1 - 0.95^{100} = 99.4\%\).
- Bonferroni for 100 tests at 5% needs \(p \le 0.0005\), a two-sided \(|z|\) of 3.48 instead of 1.96.
- Base rates: 1,000 signals, 50 real, 80% power, no correction at 5%: 47.5 false and 40 true discoveries, so
  54% of what you "found" is noise.
- BH rejects everything Bonferroni does at the same level (rank 1's line is \(q/m\)), usually more.
- With \(m = 1\) all three functions reduce to the ordinary test.

### Usual mistakes
- Walking up the sorted list and stopping at the first failure. That is a step-down rule, and it rejects
  less than BH.
- Rejecting only the p-values that are under their own line.
- Returning ranks or p-values where the question asks for original indices.
- Forgetting the running minimum, so the adjusted values are not monotone in the p-values.
- Applying the correction to the tests you report and not to all the tests you ran.

### Follow-ups an interviewer asks next
- *A uniformly better Bonferroni?* Holm: compare \(p_{(k)}\) with \(\alpha/(m - k + 1)\) and stop at the
  first failure. Same guarantee, more rejections.
- *Does BH need independence?* It holds under independence and positive dependence. Under arbitrary
  dependence, replace \(q\) by \(q/\sum_{j=1}^m \frac1j\) (Benjamini-Yekutieli).
- *All nulls true: what does BH control?* Every rejection is then false, so the false discovery rate equals
  the chance of any false positive, held at \(q\).
- *Why is BH more powerful with many real effects?* Its bar \(\frac{k}{m}q\) rises with the number of
  discoveries; Bonferroni's stays at \(q/m\).
