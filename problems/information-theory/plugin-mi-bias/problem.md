---
title: The Bias of Plug-in Mutual Information
difficulty: Hard
order: 9
minutes: 40
tags: plug-in estimator, miller-madow, mutual information, entropy, bias
---
You estimate the mutual information between a discretised signal and the next return by counting: build the
contingency table of a sample, turn counts into frequencies, and plug them into the formula. Even when the signal
is useless, the estimate is positive. This problem measures that bias **exactly**.

All logarithms are natural (**nats**), \(0 \ln 0 = 0\). The plug-in entropy of counts \(c_1, \dots, c_m\) with
\(N = \sum c_i\) is \(\hat H = -\sum_i \frac{c_i}{N}\ln\frac{c_i}{N}\); the plug-in mutual information of an \(r \times s\)
table is \(\hat I = \hat H(\text{row sums}) + \hat H(\text{column sums}) - \hat H(\text{all cells})\). Implement:

- `expected_plugin_entropy(p, n)`: \(E[\hat H]\) when the counts come from \(n\) independent draws from \(p\) (weights,
  divide by their sum). Exact, not simulated.
- `miller_madow(counts)`: the Miller-Madow estimate \(\hat H + (\hat K - 1)/(2N)\), with \(\hat K\) the number of
  symbols that were seen.
- `expected_plugin_mi(joint, n)`: \(E[\hat I]\) for a table of \(n\) independent pairs drawn from `joint` (an
  \(r \times s\) table of weights, divided by their total). Exact.

```
expected_plugin_entropy(p: list, n: int) -> float
miller_madow(counts: list) -> float
expected_plugin_mi(joint: list, n: int) -> float
```

The counts are multinomial, and enumerating every outcome is hopeless at \(n = 10^4\). Find a way to compute the
expectation in \(O(nm)\) time.

### Example
```
expected_plugin_entropy([0.5, 0.5], 2)    -> 0.3465736       # (1/2) ln 2: two draws differ half the time
expected_plugin_entropy([0.5, 0.5], 3)    -> 0.4773856
expected_plugin_entropy([1] * 20, 10)     -> 2.0148648       # true entropy ln 20 = 2.9957
miller_madow([5, 5])                      -> 0.7431472       # ln 2 + 1/20
expected_plugin_mi([[1, 1], [1, 1]], 12)  -> 0.0515194       # independent coins: the truth is 0
```

### Follow-up: how good is the correction?
Miller-Madow removes the leading \(1/N\) term of the bias. Measure what it achieves:

- `expected_mm_entropy(p, n)`: the exact \(E[\hat H + (\hat K - 1)/(2n)]\) over samples of size \(n\) from \(p\).
- `mm_mutual_information(table)`: the corrected MI from a table of counts, applying the correction to each of the
  three entropies in \(\hat I\) (with \(\hat K\) the number of nonzero rows, columns and cells respectively). It can
  be negative.

```
expected_mm_entropy(p: list, n: int) -> float
mm_mutual_information(table: list) -> float
```
```
expected_mm_entropy([1] * 20, 10)              -> 2.3661279       # better than 2.0149, still far from 2.9957
mm_mutual_information([[10, 0], [0, 10]])      -> 0.7181472       # ln 2 + 1/40
mm_mutual_information([[5, 5], [5, 5]])        -> -0.025
```

### Constraints
- \(1 \le n \le 10^4\); up to 50 symbols; tables up to \(4 \times 5\); weights \(\ge 0\) with a positive total.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).
- With \(n = 10^4\), binomial probabilities such as \(0.98^{10^4}\) underflow and \(\binom{n}{c}\) overflows a double:
  work in logarithms or with a recurrence.

### What the interviewer is probing
- Do you see that the plug-in entropy is a sum of one-count terms, so linearity of expectation reduces the
  multinomial to binomial marginals?
- Can you derive the \(-(K - 1)/(2n)\) leading bias from a second-order expansion, and say when it is accurate (many
  samples per symbol) and when it fails (undersampled alphabets)?
- For mutual information: why is the plug-in estimate biased upward under independence, by about
  \((r - 1)(s - 1)/(2n)\), and how does that connect to the likelihood-ratio (G) test?
