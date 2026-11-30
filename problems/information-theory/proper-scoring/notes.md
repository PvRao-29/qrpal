### The idea
Expected log loss is a cross-entropy, and a cross-entropy is the entropy plus a KL divergence. The entropy is the
part no report can avoid; the divergence is the price of reporting something other than the truth, and Gibbs'
inequality makes it zero only for the truth. The Brier score has the same structure with a squared distance in
place of the divergence.

### Derivation
**Log.** \(E_p[-\ln q_X] = -\sum_j p_j\ln q_j = H(p) + D(p\,\|\,q)\). Penalty \(= D(p\,\|\,q) \ge 0\), zero iff \(q = p\).

**Brier.** \(E_p\big[\sum_k (q_k - [X = k])^2\big] = \sum_k q_k^2 - 2\sum_k p_k q_k + 1 = \|q - p\|^2 + \big(1 - \|p\|^2\big)\).
Penalty \(= \|q - p\|^2\); the irreducible part \(1 - \sum p_k^2\) plays the role of the entropy.

**Decomposition.** The cross-entropy \(\mathrm{CE}(a, f) = -a\ln f - (1-a)\ln(1-f)\) is linear in \(a\), and the average
log loss of group \(k\) is \(\mathrm{CE}(\bar o_k, f_k) = H(\bar o_k) + d(\bar o_k, f_k)\). Also
\(\sum_k w_k H(\bar o_k) = H(\bar o) - \sum_k w_k\, d(\bar o_k, \bar o)\) (average of \(\mathrm{CE}(\bar o_k, \bar o)\) over groups is
\(\mathrm{CE}(\bar o, \bar o)\)). Hence
$$\mathrm{LL} = \mathrm{REL} - \mathrm{RES} + \mathrm{UNC}.$$
Resolution is the mutual information between the forecast value and the outcome in the sample: the information the
forecasts carry, whatever their labels. Reliability is what recalibration (replacing \(f_k\) by \(\bar o_k\)) removes.

**Numerics.** Compute penalties as \(\sum p\ln(p/q)\) and \(\sum (q - p)^2\) directly; differences of two expected
losses lose everything when \(q\) is close to \(p\).

### Sanity checks
- 70/30 truth, 50/50 report: log penalty 0.082 nats, Brier penalty 0.08. 99/1 report: log 0.78, Brier 0.168.
  Overconfidence costs over four times more under log loss than under Brier here, and the log penalty is unbounded.
- A constant forecast has zero resolution; a perfectly calibrated one has zero reliability.
- \(\mathrm{UNC} \le \ln 2 = 0.693\): the log loss of the best constant forecast is at most that of a coin.

### Usual mistakes
- Forgetting that outcomes with \(p_j = 0\) do not count: a report of 0 on an impossible outcome is fine.
- Computing the Brier score only on the realised component (\((1 - q_j)^2\)) for a multi-class problem: the full
  vector score is the proper one.
- Thinking a lower log loss always means better skill: two forecasters with the same LL can differ in REL and RES.
- Grouping forecasts that are only approximately equal; the identity holds for exact groups.

### Follow-ups an interviewer asks next
- *Which scores are proper?* Every strictly proper score comes from a strictly convex function of the report (the
  negative of its expected score at the truth); log loss uses negative entropy, Brier uses \(\|p\|^2\).
- *Why do traders care?* A model trained to minimise log loss is trying to report true probabilities; its
  out-of-sample log loss improvement over the base rate, \(\mathrm{RES} - \mathrm{REL}\), is an information measure of edge.
- *Is the linear score \(q_j\) proper?* No: its expected value \(\sum_j p_j q_j\) is maximised by putting all mass on
  the most likely outcome.
