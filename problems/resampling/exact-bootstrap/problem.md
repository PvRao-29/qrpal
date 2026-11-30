---
title: The Exact Bootstrap
difficulty: Medium
order: 5
minutes: 25
tags: bootstrap, counting, order statistics
---
The bootstrap replaces the unknown distribution of the data by the **empirical** one: a resample is \(n\) draws,
with replacement, from the \(n\) observed points, each draw equally likely to be any point. There are \(n^n\)
ordered resamples, all equally likely. In practice you draw a few thousand of them at random; here you will
compute the bootstrap answer **exactly**, as if you had drawn all of them.

First, how many genuinely different resamples are there? Two ordered resamples are the same resample if they
draw every observation (by position, so equal values still count as different observations) the same number
of times.

```
distinct_resamples(n: int) -> int
```

Then, for a statistic \(T\), return `[bias, se]` of its exact bootstrap distribution over all \(n^n\) ordered
resamples \(x^*\): `bias` \(= E^*[T(x^*)] - T(x)\) and `se` \(= \sqrt{E^*[(T(x^*) - E^*[T(x^*)])^2]}\) (the expectation is
the plain average over the \(n^n\) resamples, so the variance divides by \(n^n\)).

| `stat` | \(T\) |
|---|---|
| `"mean"` | the mean |
| `"median"` | the middle value for odd \(n\), the average of the two middle values for even \(n\) |
| `"midrange"` | \((\min + \max)/2\) |
| `"plugin_sd"` | \(\sqrt{\frac1n\sum_i (x_i - \bar x)^2}\) (divide by \(n\)) |

```
exact_bootstrap(xs: list, stat: str) -> list
```

### Example
```
distinct_resamples(3)                           -> 10
exact_bootstrap([0, 1], "plugin_sd")            -> [-0.25, 0.25]
exact_bootstrap([1, 2, 3, 4, 10], "mean")       -> [0.0, 1.4142136]
exact_bootstrap([1, 2, 3, 4, 10], "median")     -> [0.2896, 1.8721463]
```

With `[0, 1]` the four resamples are (0, 0), (0, 1), (1, 0) and (1, 1), with plug-in standard deviations 0, 0.5,
0.5 and 0: the bootstrap mean is 0.25 against \(T(x) = 0.5\), and the bootstrap standard deviation is 0.25.

### Follow-up: the median of a large sample
For odd \(n\) the bootstrap distribution of the median has a closed form: work out the probability that the
resample median is at most the \(k\)-th smallest observation. Return `[bias, se]` for the median, as above, for
samples far too large to enumerate. Return `None` for even \(n\).

```
bootstrap_median(xs: list) -> list
```

```
bootstrap_median([1, 2, 3])        -> [0.0, 0.7200823]     # sqrt(14/27)
bootstrap_median([1, 2, 3, 4, 10]) -> [0.2896, 1.8721463]
```

### Constraints
- `distinct_resamples`: \(1 \le n \le 30\); the answer is an exact integer.
- `exact_bootstrap`: \(1 \le n \le 9\), values may repeat. \(9^9\) is 387 million: listing ordered resamples is too
  slow beyond \(n = 7\) or so.
- `bootstrap_median`: \(1 \le n \le 1001\). Some samples sit at a level of \(10^4\) with spread about 1: moments
  computed as \(E[T^2] - E[T]^2\) there lose about eleven digits. Centre the data first.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Do you see that only the multiset of counts matters, and can you count multisets and weight them correctly
  (the weights are not equal)?
- Can you reason about an order statistic of a resample through a binomial count?
- Do you know what the Monte Carlo bootstrap adds on top of this (simulation error of order \(1/\sqrt B\)) and what
  it cannot fix (the bootstrap's own error, from using the empirical distribution)?
