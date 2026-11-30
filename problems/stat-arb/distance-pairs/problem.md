---
title: Pairs by Distance
difficulty: Easy
order: 1
minutes: 10
tags: pairs trading, distance method, sorting
---
The simplest way to find pairs in a universe of stocks needs no model at all. Rescale every price path so that it
starts at 1, measure how far apart two rescaled paths stay, and call the closest ones pairs.

For a price path \(P_0, \dots, P_{n-1}\) the **normalised path** is \(n_t = P_t / P_0\) (a total-return index that
starts at 1). The **distance** between two stocks is the sum of squared differences of their normalised paths:

$$\mathrm{SSD}(a, b) = \sum_{t=0}^{n-1} \big(n^a_t - n^b_t\big)^2 .$$

```
normalised_path(prices: list) -> list
ssd(prices_a: list, prices_b: list) -> float
closest_pairs(prices: list, k: int) -> list        # prices[i] is the path of stock i
```

- `normalised_path`: `None` if the list is empty.
- `ssd`: the two paths have the same length \(n \ge 1\).
- `closest_pairs`: among all pairs \([i, j]\) with \(i < j\), the \(k\) with the smallest distance, smallest first.
  Equal distances are ordered by \(i\), then \(j\). If there are fewer than \(k\) pairs, return all of them (fewer
  than two stocks gives `[]`).

### Example
```
A = [10, 11, 12, 11]      # normalised: 1, 1.1, 1.2, 1.1
B = [20, 21, 23, 22]      # normalised: 1, 1.05, 1.15, 1.1
C = [5, 6, 5, 6]          # normalised: 1, 1.2, 1, 1.2
ssd(A, B)                    -> 0.005
ssd(A, C)                    -> 0.06
closest_pairs([A, B, C], 2)  -> [[0, 1], [1, 2]]          # distances 0.005, 0.055, 0.06
```

### Follow-up: trading the divergence
Pick a pair and split its history: indices \(0, \dots, F - 1\) are the **formation** window and \(F, \dots, n-1\) the
trading period. Let \(d_t = n^a_t - n^b_t\) be the gap between the normalised paths (both normalised by their price
at index 0), and \(\sigma\) the **population** standard deviation (divisor \(F\)) of \(d_0, \dots, d_{F-1}\).

```
divergence_positions(prices_a: list, prices_b: list, formation: int, threshold: float) -> list
```

Starting flat, for each \(t = F, \dots, n - 1\) in order:
- **flat**: if \(d_t > \) `threshold` \(\cdot\,\sigma\), go \(-1\) (short \(a\), long \(b\): \(a\) has run ahead); if
  \(d_t < -\)`threshold`\(\cdot\,\sigma\), go \(+1\); otherwise stay flat.
- **\(+1\)**: close (go flat) if \(d_t \ge 0\), otherwise hold. **\(-1\)**: close if \(d_t \le 0\), otherwise hold.
- The bar on which a position closes opens nothing new.

Return the positions for \(t = F, \dots, n - 1\) (an empty list if \(F = n\)). Return `None` if \(F < 2\), if
\(F > n\), or if \(\sigma = 0\).

```
PA = [40, 41.2, 39.6, 41.6, 41.6, 40.4, 41.4, 41.2, 41.6, 41.6]
PB = [50, 51, 50, 52, 51, 50, 52, 53, 52, 51]
divergence_positions(PA, PB, 4, 2.0)  -> [-1, -1, 0, 1, 0, -1]
```

The gaps are \(0, 0.01, -0.01, 0\) in formation (\(\sigma = 0.00707\), band \(0.01414\)), then
\(0.02, 0.01, -0.005, -0.03, 0, 0.02\).

### Constraints
- Prices are positive, at most 2 decimal places; up to 60 stocks and 500 days.
- Distances are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)); pairs and positions exactly.
- Ties in `closest_pairs` only occur between pairs whose distances are computed from identical numbers (flat or
  duplicated paths), so they are exact in floating point too. No trading-period gap lies within \(10^{-9}\) of the
  band; a gap that is zero in exact arithmetic is also zero when computed in floats.

### What the interviewer is probing
- Do you normalise before comparing, so that price levels do not decide which stocks look alike?
- Can you rank all pairs cleanly, with a stated tie rule, and say what the \(O(N^2)\) pair count means for a
  universe of 3,000 stocks?
- Do you see what the distance method leaves out: no hedge ratio (it trades one dollar against one dollar), no test
  that the gap mean-reverts, and a lot of pairs tried, so the best-looking ones are partly luck?
