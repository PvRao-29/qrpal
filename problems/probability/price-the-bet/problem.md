---
title: Price the Bet
difficulty: Medium
order: 10
minutes: 20
tags: binomial, normal approximation, expected value
refs: Bester, Interview Primer, question 10
---
A coin lands heads with probability \(p\). It will be flipped \(n\) times, independently. You are offered a
ticket that pays `payout` if **at least** \(k\) of the flips are heads, and nothing otherwise.

The fair price of the ticket is its expected payoff, the price at which neither buyer nor seller has an edge.
Return it, using the exact binomial distribution.

```
fair_price(n: int, k: int, payout: float, p: float) -> float
```

### Example
```
fair_price(3, 2, 8, 0.5)      -> 4.0          # P(at least 2 heads in 3) = 1/2
fair_price(100, 60, 10, 0.5)  -> 0.28443...   # so paying 1 to play is a bad trade
fair_price(10, 0, 5, 0.3)     -> 5.0          # k = 0 always pays
```

### Follow-up: the mental-math version
Across a table you would not add up forty binomial terms; you would use the normal approximation. Return the
price given by the normal approximation **with continuity correction**, using exactly this convention:

$$P(X \ge k) \;\approx\; 1 - \Phi\!\left(\frac{k - \tfrac12 - np}{\sqrt{np(1-p)}}\right),$$

where \(\Phi\) is the standard normal CDF. The price is `payout` times this number, with no clamping or other
adjustment.

```
normal_approx_price(n: int, k: int, payout: float, p: float) -> float
```

```
normal_approx_price(100, 60, 10, 0.5)  -> 0.28716...   # z = 1.9; compare the exact 0.28443...
normal_approx_price(9, 5, 2, 0.5)      -> 1.0          # z = 0
```

`math.erf`, `math.erfc` or `statistics.NormalDist` will give you \(\Phi\).

### Constraints
- \(1 \le n \le 1000\), \(0 \le k \le n + 1\), \(0 \le p \le 1\), \(0 <\) `payout` \(\le 1000\)
- In the follow-up, \(1 \le k \le n\) and \(0 < p < 1\).
- Answers are checked to a relative tolerance of \(10^{-9}\) (with an absolute floor of \(10^{-12}\)).

### What the interviewer is probing
- Do you say "price = expected payoff" and reduce the question to one tail probability?
- Can you get a number quickly (mean 50, standard deviation 5, so 60 is two standard deviations out) and then
  say which way that estimate is off, and why?
- Do you know what the continuity correction is for, and which way it goes?
