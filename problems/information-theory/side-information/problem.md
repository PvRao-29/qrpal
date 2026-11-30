---
title: What a Tip Is Worth
difficulty: Medium
order: 5
minutes: 20
tags: mutual information, side information, doubling rate
concepts: gambling-information
---
The horse race again: horse \(x\) pays \(o_x\)-for-1, races repeat independently, and you bet your whole wealth
every race (no cash), so the growth rate of a betting rule is \(E[\log_2 S]\) where \(S = b(X)\,o_X\) is the factor
your wealth is multiplied by. Now, before each race, you see a **signal** \(Y\) (a tip, a weather report, an order
flow imbalance) that is correlated with the winner \(X\). The joint distribution of \((X, Y)\) is given as a table
of nonnegative weights, `joint[x][y]` \(\propto P(X = x, Y = y)\) (divide by the total).

- `mutual_information_bits(joint)`: \(I(X;Y)\) in bits, with \(0 \log 0 = 0\).
- `side_info_gain(joint, odds)`: the growth-optimal doubling rate when you may choose your bets **after** seeing
  \(Y\), minus the growth-optimal doubling rate without \(Y\). Both fully invested, in bits per race.

Derive the second one before you code it. You may use the result of the previous problem: without a signal the
best bets are \(b(x) = p(x)\).

```
mutual_information_bits(joint: list) -> float
side_info_gain(joint: list, odds: list) -> float
```

### Example
```
mutual_information_bits([[1, 2], [2, 4]])     -> 0.0            # X and Y independent
mutual_information_bits([[3, 1], [1, 3]])     -> 0.1887219      # the tip names the winner 3 times in 4
side_info_gain([[3, 1], [1, 3]], [2, 2])      -> 0.1887219
side_info_gain([[3, 1], [1, 3]], [1.3, 6])    -> 0.1887219
side_info_gain([[1, 0], [0, 1]], [2, 2])      -> 1.0
```

### Follow-up: a tip you misread
You see \(y\) and bet `belief[y]`, a distribution over horses (note the order of the indices: `belief[y][x]` is
your probability for horse \(x\) after signal \(y\)), instead of the true conditional \(p(x \mid y)\). Return your
doubling rate minus the growth-optimal rate **without** the signal, in bits, or `None` if it is \(-\infty\) (you
put nothing on a horse that can win after some signal that occurs). Signals with probability 0 never happen and
their beliefs are ignored.

```
misinformed_gain(joint: list, odds: list, belief: list) -> float
```
```
misinformed_gain([[3, 1], [1, 3]], [2, 2], [[0.99, 0.01], [0.01, 0.99]])  -> -0.6718387
```
An overconfident reading of a genuinely useful tip does worse than ignoring it. Find the general formula and say
exactly when misreading costs more than the tip is worth.

### Constraints
- The table has between 1 and 8 rows (horses) and between 1 and 8 columns (signals); weights are \(\ge 0\) with a
  positive total. Rows or columns of zeros are allowed. Odds are in \((1, 100]\); beliefs are nonnegative and each
  `belief[y]` sums to 1.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Can you show that the increase in the growth rate is exactly \(I(X;Y)\), and explain why the odds drop out?
- Do you see the information-theoretic budget: a signal can add at most its mutual information to the growth rate,
  however it is used?
- Can you decompose the cost of using a wrong conditional model, and connect it to the shortfall of the previous
  problem?
