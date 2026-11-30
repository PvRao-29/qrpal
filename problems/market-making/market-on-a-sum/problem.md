---
title: A Market on a Sum
difficulty: Medium
order: 4
minutes: 20
tags: market making, variance, conditioning
refs: Max Dama on Automated Trading, §3.1 (Market Making and Betting) and §9 (Fix-it Game); MIT Quant Bible, §6.2 (Theory)
---
"Make me a market on the total of these dice." A sensible answer is your fair value plus and minus some number
of standard deviations: tight when you are sure, wide when you are not. So the real work is getting the mean
and the standard deviation of the total right.

Roll `n` fair dice, each with faces \(1, 2, \dots, \text{sides}\).

```
sum_stats(n: int, sides: int) -> list             # [mean, sd] of the total
quote(n: int, sides: int, z: float) -> list       # [mean - z * sd, mean + z * sd]
```

`sd` is the standard deviation of the total (the square root of its variance).

### Example
```
sum_stats(1, 6)   -> [3.5, 1.70782...]      # sd = sqrt(35/12)
quote(100, 2, 2)  -> [140.0, 160.0]         # 100 coins scored 1 or 2: 150 plus or minus 2 * 5
```

### Follow-up 1: a random number of terms
Now the number of terms is itself random. The total is \(S = X_1 + \dots + X_N\), where the \(X_i\) are
independent with a common mean `mean_x` and variance `var_x`, and the count \(N\) is a non-negative integer
random variable, independent of the \(X_i\), with mean `mean_n` and variance `var_n`.

```
random_sum_stats(mean_n: float, var_n: float, mean_x: float, var_x: float) -> list     # [mean, VARIANCE] of S
```

Note that this one returns the **variance**, not the standard deviation.

```
random_sum_stats(2, 0, 3.5, 35/12)        -> [7.0, 5.8333...]      # a fixed count: just two dice
random_sum_stats(3.5, 35/12, 3.5, 35/12)  -> [12.25, 45.9375]      # roll a die, then roll that many dice
```

### Follow-up 2: cards being turned over
`deck` lists the face value of every card in a deck, one entry per card, so values may repeat. A contract
settles at the total of some cards from this deck. The cards in `known` have already been turned face up, and
`n_unknown` more cards will be dealt at random, **without replacement**, from the cards not yet seen.

```
fair_value(deck: list, known: list, n_unknown: int) -> list     # [mean, sd] of the final total
```

The final total is the sum of the known cards plus the sum of the `n_unknown` cards still to come.

```
fair_value([1, 2, 3, 4], [], 2)   -> [5.0, 1.29099...]    # sd = sqrt(5/3), not sqrt(5/2)
fair_value([1, 2, 3, 4], [4], 1)  -> [6.0, 0.81649...]    # the 4 is showing; one of 1, 2, 3 to come
```

### Constraints
- \(1 \le n \le 10^6\), \(1 \le \text{sides} \le 1000\), \(z \ge 0\).
- `mean_n`, `var_n` and `var_x` are \(\ge 0\); `mean_x` can be any real number.
- Every card in `known` is in `deck` (each entry of `known` uses up one matching entry of `deck`), at most 200
  cards, and \(0 \le\) `n_unknown` \(\le\) the number of unseen cards.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-6}\) when the answer is 0), so
  use closed forms, not simulation.

### What the interviewer is probing
- Means and variances of independent terms add, so the width of your market grows like \(\sqrt{n}\), not \(n\).
- With a random count there are two sources of risk, and you need the law of total variance to combine them.
- When information arrives (a card is shown) both your fair value and your width change, and draws without
  replacement are negatively correlated, which makes you tighter than the independent formula says.
