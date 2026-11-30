---
title: Knowing When to Stop
difficulty: Hard
order: 16
minutes: 45
tags: sequential test, likelihood ratio, hypothesis test, random walk
refs: Bester, Interview Primer, question 38 (a random walk between two barriers, by optional stopping) and ch. 3.1.6 (Likelihood); Zhou, ch. 5.2 (Martingale and random walk); MIT Quant Bible, §4.5 (The Econometrics Perspective)
---
You are watching a coin (a strategy's win/loss record, say) one flip at a time and want to decide between
two hypotheses about its heads probability, \(H_0: p = p_0\) and \(H_1: p = p_1\) with \(p_1 > p_0\). Testing
after every flip with an ordinary fixed-sample test is invalid: peek often enough and a fair coin will look
biased. Wald's **sequential probability ratio test** (SPRT) is built for peeking.

After each flip, update the **likelihood ratio** of the data so far, \(\Lambda_n = \dfrac{P(\text{flips} \mid p_1)}{P(\text{flips} \mid p_0)}\),
and compare it with two thresholds set by the error rates you will tolerate, \(\alpha\) (deciding \(H_1\) when
\(H_0\) is true) and \(\beta\) (deciding \(H_0\) when \(H_1\) is true):

$$A = \frac{1 - \beta}{\alpha}, \qquad B = \frac{\beta}{1 - \alpha}.$$

Stop and decide \(H_1\) the first time \(\Lambda_n \ge A\); stop and decide \(H_0\) the first time
\(\Lambda_n \le B\); otherwise take another flip.

`flips` is a list of outcomes (1 = heads, 0 = tails) in the order they arrive. Return `[decision, n_used]`:
`decision` is `"H1"`, `"H0"`, or `"continue"` if the list runs out before either threshold is reached, and
`n_used` is the number of flips consumed when the test stopped (`len(flips)` if it never stopped). Flips
after the stopping point must not affect the answer.

```
sprt(flips: list, p0: float, p1: float, alpha: float, beta: float) -> list
```

### Example
With \(p_0 = 0.5\), \(p_1 = 0.75\) and \(\alpha = \beta = 0.05\) the thresholds are \(A = 19\) and \(B = 1/19\).
A head multiplies \(\Lambda\) by \(0.75/0.5 = 1.5\) and a tail by \(0.25/0.5 = 0.5\).

```
sprt([1, 1, 1, 1, 1, 1, 1, 1, 1, 1], 0.5, 0.75, 0.05, 0.05) -> ["H1", 8]        # 1.5^8 = 25.6 >= 19; 1.5^7 = 17.1 is not
sprt([0, 0, 0, 0, 0, 0, 0, 0, 0, 0], 0.5, 0.75, 0.05, 0.05) -> ["H0", 5]        # 0.5^5 = 1/32 <= 1/19
sprt([1, 1, 0], 0.5, 0.75, 0.05, 0.05)                      -> ["continue", 3]
```

Work with \(\log\Lambda_n\): it is a running sum, one of two fixed increments per flip.

### Follow-up: how long will it take?
Let \(z\) be the change in \(\log\Lambda\) from one flip, \(u = \log(p_1/p_0)\) for a head and
\(d = \log\frac{1-p_1}{1-p_0}\) for a tail, and let \(a = \log A\), \(b = \log B\). Suppose the true heads
probability is `p_true`, which need not be \(p_0\) or \(p_1\). **Wald's approximation** pretends that the walk
\(S_n = \log\Lambda_n\) lands exactly on a threshold when it stops (it ignores the overshoot). Two facts then
determine the expected number of flips \(E[N]\):

1. If \(h \ne 0\) satisfies \(E[e^{hz}] = p_{\text{true}}\,e^{hu} + (1 - p_{\text{true}})\,e^{hd} = 1\), then \(e^{hS_n}\) is a
   martingale and \(E[e^{hS_N}] = 1\). With \(\pi\) the probability of stopping at the upper threshold, that
   reads \(\pi e^{ha} + (1 - \pi)e^{hb} = 1\).
2. Wald's identity: \(E[S_N] = E[N] \cdot E[z]\), and \(E[S_N] = \pi a + (1 - \pi) b\).

Return the resulting \(E[N]\). The equation in (1) has exactly one non-zero root whenever the drift
\(E[z] = p_{\text{true}}u + (1 - p_{\text{true}})d\) is not zero; the root has the opposite sign to the drift, and you
will need to find it numerically (check that \(h = 1\) works when \(p_{\text{true}} = p_0\), and \(h = -1\) when
\(p_{\text{true}} = p_1\)). If \(|E[z]| < 10^{-12}\), return `None`: the formula is \(0/0\) there.

```
expected_sample_size(p0: float, p1: float, alpha: float, beta: float, p_true: float) -> float
```

```
expected_sample_size(0.5, 0.6, 0.05, 0.05, 0.5)  -> 129.83173
expected_sample_size(0.5, 0.6, 0.05, 0.05, 0.6)  -> 131.60802
expected_sample_size(0.5, 0.6, 0.05, 0.05, 0.56) -> 207.85245      # slowest when the truth is in between
expected_sample_size(0.4, 0.6, 0.05, 0.05, 0.5)  -> None
```

### Constraints
- \(0 < p_0 < p_1 < 1\), \(0 < \alpha, \beta < 0.5\), \(0 < p_{\text{true}} < 1\); up to 5000 flips.
- In the `sprt` tests \(\log\Lambda_n\) is never within \(10^{-9}\) of a threshold, so rounding (or \(\ge\) against
  \(>\)) never decides the answer.
- In the follow-up tests the drift is either zero up to rounding (\(p_0 + p_1 = 1\) with
  \(p_{\text{true}} = 0.5\)) or at least \(10^{-3}\) in absolute value, and \(|ha|\) and \(|hb|\) stay below 300, so
  the exponentials do not overflow. Answers are checked to a relative tolerance of \(10^{-6}\).

### What the interviewer is probing
- Do you see the test as a random walk between two barriers, with a drift that depends on which hypothesis
  is true?
- Can you explain where \(A\) and \(B\) come from, and why repeated peeking does not break this test when it
  breaks a fixed-sample one?
- Can you combine two martingale identities into a hitting probability and an expected duration, and find
  the root you need without a library?
