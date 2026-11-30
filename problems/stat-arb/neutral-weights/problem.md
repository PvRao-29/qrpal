---
title: Neutral in Dollars or in Beta
difficulty: Easy
order: 5
minutes: 10
tags: market neutral, beta, linear systems
---
A long-short book is "neutral" with respect to something when that exposure nets to zero. The two you meet first:

- **dollar neutral**: the long dollars equal the short dollars, \(\sum_i w_i = 0\);
- **beta neutral**: the book has no exposure to the market, \(\sum_i w_i\beta_i = 0\), where \(\beta_i\) is stock
  \(i\)'s beta to the market.

`weights[i]` is the dollar position in stock \(i\) (negative = short) and `betas[i]` its beta. Keep every long
position as it is and multiply **every** short by the same factor \(k > 0\):

```
dollar_neutral(weights: list) -> list     # the rescaled book
beta_neutral(weights: list, betas: list) -> list
```

Return `None` if no positive \(k\) achieves neutrality (for example, a book with no shorts, or one whose shorts add
beta instead of removing it). Positions of zero stay zero.

### Example
```
weights = [100, -80, -40];  betas = [1.2, 0.8, 0.5]
dollar_neutral(weights)          -> [100.0, -66.667, -33.333]     # k = 100/120
beta_neutral(weights, betas)     -> [100.0, -114.286, -57.143]    # k = 120/84
```

The beta-neutral book is short $71.43 net: long a high-beta stock, short low-beta ones, you need more short dollars
to cancel the market exposure.

### Follow-up: both at once
Scaling the shorts gives you one knob, so you can hit one target. With two hedge instruments (say an index future
with beta \(b_1\) and a low-volatility fund with beta \(b_2\)) you can hit both. Return the dollar positions
\([h_1, h_2]\) to add so that the whole book, hedges included, is dollar-neutral **and** beta-neutral. `None` if no
unique pair exists.

```
hedge_both(weights: list, betas: list, beta_1: float, beta_2: float) -> list

hedge_both([100, -80, -40], [1.2, 0.8, 0.5], 1.0, 0.3)   -> [-60.0, 80.0]
```

### Constraints
- Up to 200 names; weights up to \(10^6\) in size with at most 2 decimals; betas between \(-2\) and 3.
- Checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\)).

### What the interviewer is probing
- Do you know that dollar neutrality and beta neutrality are different constraints, and which one removes market
  risk?
- Can you see when a constraint is infeasible with the knob you have (a single scale factor), and how many
  instruments you need to meet several constraints?
- Do you set up and solve the small linear system cleanly, and spot when it is singular?
