---
title: The Horse Race and the Doubling Rate
difficulty: Medium
order: 4
minutes: 25
tags: doubling rate, horse race, kelly criterion, kl divergence
concepts: gambling-information, sizing
---
\(m\) horses run a race again and again, independently. Horse \(i\) wins with probability \(p_i\) and pays
**\(o_i\)-for-1**: every dollar bet on it returns \(o_i\) dollars (stake included) if it wins, and nothing otherwise.
Before each race you split your whole wealth: a fraction \(b_i \ge 0\) on horse \(i\) and the rest,
\(c = 1 - \sum_i b_i \ge 0\), kept in cash. If horse \(i\) wins your wealth is multiplied by \(S_i = c + b_i o_i\).
Using the same fractions every race, \(\frac1n \log_2(\text{wealth after } n \text{ races})\) converges to the
**doubling rate**

$$W(b) = \sum_i p_i \log_2 (c + b_i o_i) \quad\text{bits per race}$$

(horses with \(p_i = 0\) contribute nothing). Implement:

- `doubling_rate(p, odds, bets)`: \(W\) for the given bets, with the cash \(c = 1 - \sum b_i\). Return `None` if
  \(W = -\infty\) (some horse with \(p_i > 0\) leaves you with nothing).
- `max_rate_fully_invested(p, odds)`: the largest \(W\) over bets with \(\sum_i b_i = 1\) (no cash). Derive the
  optimal bets first; they are simple.
- `rate_shortfall(p, odds, bets)`: for fully invested `bets`, how many bits per race they lose against the optimum
  (`max_rate_fully_invested - doubling_rate`), or `None` if that is infinite. Find a closed form and notice what it
  does not depend on.

```
doubling_rate(p: list, odds: list, bets: list) -> float
max_rate_fully_invested(p: list, odds: list) -> float
rate_shortfall(p: list, odds: list, bets: list) -> float
```

### Example
```
p = [0.5, 0.25, 0.25];  odds = [2, 4, 4]              # fair odds: o_i = 1 / p_i
doubling_rate(p, odds, p)                  -> 0.0
doubling_rate(p, odds, [1/3, 1/3, 1/3])    -> -0.0849625
rate_shortfall(p, odds, [1/3, 1/3, 1/3])   -> 0.0849625
rate_shortfall(p, [1.5, 10, 2.5], [1/3, 1/3, 1/3]) -> 0.0849625
max_rate_fully_invested([0.5, 0.25, 0.125, 0.125], [4, 4, 4, 4]) -> 0.25
```

### Follow-up: the track take and the cash option
When the track keeps a cut, \(\sum_i 1/o_i > 1\), and putting all your wealth on the horses every race can be a
losing proposition even with the best bets. With cash allowed, find the growth-optimal allocation
\([c, b_1, \dots, b_m]\) that maximises \(W\) over all \(c, b_i \ge 0\) with \(c + \sum b_i = 1\).

The answer is unique when \(\sum_i 1/o_i \ne 1\). When \(\sum_i 1/o_i \le 1\), return \(c = 0\) and \(b = p\) (show that
this is optimal; for \(\sum 1/o_i = 1\) it is a convention, since cash can then be replicated by betting \(c/o_i\) on
every horse).

```
kelly_race(p: list, odds: list) -> list          # [cash, b_1, ..., b_m]
```
```
kelly_race([0.5, 0.5], [2.5, 1.2])      -> [0.8333333, 0.1666667, 0.0]
kelly_race([0.3, 0.7], [3.0, 1.3])      -> [1.0, 0.0, 0.0]
kelly_race([0.5, 0.25, 0.25], [2, 4, 4]) -> [0.0, 0.5, 0.25, 0.25]
```
The first is a single bet you have seen before. Which horses are worth backing in general, and why is it not
simply "every horse with \(p_i o_i > 1\)"?

### Constraints
- \(1 \le m \le 12\); \(p_i \ge 0\) with \(\sum p_i = 1\); \(1 < o_i \le 100\); bets are \(\ge 0\) with \(\sum b_i \le 1\).
- Doubling rates are in **bits**. All answers are checked to a relative tolerance of \(10^{-9}\) (absolute
  \(10^{-12}\)).
- One hidden shortfall test has bets one part in a million away from the optimum; its answer is about
  \(3 \times 10^{-12}\) bits, so a difference of two doubling rates will not reach the tolerance.

### What the interviewer is probing
- Do you maximise expected log wealth, and can you show the optimum is proportional betting with a Lagrange
  multiplier or with Gibbs' inequality?
- Can you recognise the shortfall as a relative entropy, and explain why it does not depend on the odds?
- With a track take: can you set up the KKT conditions, explain the cash option as a "horse" that pays 1 on every
  outcome, and derive which horses enter the bet?
