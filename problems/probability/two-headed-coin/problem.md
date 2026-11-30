---
title: The Two-Headed Coin
difficulty: Easy
order: 3
minutes: 10
tags: bayes, conditional probability, odds
refs: Bester, Interview Primer, question 41; MIT Quant Bible, §2.1; Max Dama on Automated Trading, §3.2; Zhou, ch. 4.3 (Unfair coin)
---
A bag holds `n_coins` coins. Exactly `n_double` of them have heads on both sides; the rest are ordinary fair
coins. You draw one coin uniformly at random and, without inspecting it, flip it `heads` times. Every flip
lands heads.

What is the probability that the coin in your hand is one of the double-headed ones?

Derive the answer for general inputs, then return it.

```
posterior_double_headed(n_coins: int, n_double: int, heads: int) -> float
```

### Example
```
posterior_double_headed(1000, 1, 10) -> 0.50617...   # 1024/2023: ten heads only just beat a 1-in-1000 prior
posterior_double_headed(5, 1, 5)     -> 0.88888...   # 8/9
posterior_double_headed(50, 3, 0)    -> 0.06         # no flips, no evidence: the prior 3/50
```

### Follow-up: the next flip
You flip the same coin one more time. Given that the first `heads` flips were all heads, what is the
probability that this flip is heads as well?

```
prob_next_heads(n_coins: int, n_double: int, heads: int) -> float
```

```
prob_next_heads(1000, 1, 10) -> 0.75308...   # 3047/4046
prob_next_heads(10, 0, 4)    -> 0.5          # no rigged coin in the bag: the streak means nothing
```

### Constraints
- \(1 \le\) `n_coins` \(\le 10^6\), \(0 \le\) `n_double` \(\le\) `n_coins`, \(0 \le\) `heads` \(\le 60\)
- Flips of a given coin are independent; a fair coin lands heads with probability exactly \(1/2\).
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you start from the prior (how rare the rigged coin is) instead of from how unlikely ten heads are?
- Can you do it in odds, so that "each head doubles the odds" gives the answer without algebra?
- In the follow-up, do you see that the flips are independent only *given* the coin, so the streak does change
  the forecast for the next flip?
