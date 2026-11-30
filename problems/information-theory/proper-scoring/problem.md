---
title: Log Loss Is a Proper Score
difficulty: Medium
order: 7
minutes: 20
tags: scoring rules, log loss, brier score, kl divergence
---
A forecaster reports a probability vector \(q\) over \(m\) outcomes, then outcome \(j\) happens and the forecast is
scored. Two common scores, both losses (lower is better):

- **log loss**: \(-\ln q_j\) (natural log, so **nats**);
- **Brier score**: \(\sum_k (q_k - [k = j])^2\), the squared distance between the report and the indicator of what
  happened.

If outcomes actually follow \(p\), the forecaster's expected loss is a function of the report. A scoring rule is
**strictly proper** if reporting \(q = p\) is the unique way to minimise it. Implement:

- `expected_log_loss(p, q)` and `expected_brier(p, q)`: expected losses when \(X \sim p\). The log loss is
  infinite (`None`) if \(q_j = 0\) for an outcome with \(p_j > 0\); outcomes with \(p_j = 0\) contribute nothing.
- `misreport_penalty(p, q, rule)`, with `rule` `"log"` or `"brier"`: the expected loss of reporting \(q\) minus the
  expected loss of reporting \(p\), or `None` if infinite. Find both in closed form and use them: one is a quantity
  you have met before.

```
expected_log_loss(p: list, q: list) -> float
expected_brier(p: list, q: list) -> float
misreport_penalty(p: list, q: list, rule: str) -> float
```

### Example
```
expected_log_loss([0.5, 0.5], [0.5, 0.5])         -> 0.6931472     # ln 2
expected_log_loss([0.5, 0.5], [1.0, 0.0])         -> None
expected_brier([0.7, 0.3], [1.0, 0.0])            -> 0.6
misreport_penalty([0.7, 0.3], [0.5, 0.5], "log")   -> 0.0822829
misreport_penalty([0.7, 0.3], [0.5, 0.5], "brier") -> 0.08
misreport_penalty([0.7, 0.3], [0.99, 0.01], "log") -> 0.7777220
```
Under which rule is overconfidence punished harder, and what happens to each penalty as a report puts probability
near 0 on something that can happen?

### Follow-up: where the log loss of a forecaster comes from
Now look at a track record: binary forecasts \(f_i\) (the probability of outcome 1) and outcomes \(o_i \in \{0, 1\}\),
\(i = 1, \dots, N\). Group the forecasts by their exact value: group \(k\) has \(n_k\) forecasts all equal to \(f_k\),
and \(\bar o_k\) is the fraction of 1s among their outcomes; \(\bar o\) is the fraction of 1s overall. With
\(d(a, b) = a\ln\frac{a}{b} + (1 - a)\ln\frac{1 - a}{1 - b}\) the divergence between Bernoulli(\(a\)) and Bernoulli(\(b\)),
return

- the average log loss \(\mathrm{LL} = -\frac1N\sum_i \big[o_i \ln f_i + (1 - o_i)\ln(1 - f_i)\big]\),
- **reliability** \(\mathrm{REL} = \sum_k \frac{n_k}{N}\, d(\bar o_k, f_k)\) (miscalibration),
- **resolution** \(\mathrm{RES} = \sum_k \frac{n_k}{N}\, d(\bar o_k, \bar o)\) (how much the forecasts separate cases),
- **uncertainty** \(\mathrm{UNC} = -\bar o\ln\bar o - (1 - \bar o)\ln(1 - \bar o)\),

as `[LL, REL, RES, UNC]` in nats, or `None` if the log loss is infinite (a forecast of 0 or 1 that was wrong).
These satisfy an exact identity. Find it; it is a good check of your code.

```
log_loss_decomposition(forecasts: list, outcomes: list) -> list
```
```
log_loss_decomposition([0.5, 0.5, 0.5, 0.5], [1, 0, 1, 1])  -> [0.6931472, 0.1308120, 0.0, 0.5623351]
```

### Constraints
- \(1 \le m \le 50\); \(p\) and \(q\) are probability vectors (nonnegative, summing to 1 up to rounding: use the
  numbers as given). Follow-up: \(1 \le N \le 1000\), forecasts in \([0, 1]\).
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)). Two hidden penalty tests use a
  report one part in a million away from \(p\) (both vectors summing to exactly 1), with answers near
  \(10^{-12}\), and are checked with the relative tolerance only. A difference of two expected losses will not pass
  them, and neither will \(\sum_j p_j\ln(p_j/q_j)\) term by term: its terms are of order \(10^{-6}\) and cancel. Write
  each term as something of second order in \(q_j - p_j\) plus a part that sums to zero.

### What the interviewer is probing
- Can you show that the log score's penalty for misreporting is a KL divergence, hence nonnegative and zero only
  for honest reports?
- Do you know why the Brier score is also proper, and how its bounded quadratic penalty differs from the log
  score's unbounded one?
- Can you split a forecaster's log loss into what is fixable by recalibration and what reflects real skill, and
  connect resolution to mutual information?
