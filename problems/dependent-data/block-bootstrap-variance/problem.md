---
title: The Block Bootstrap, Exactly
difficulty: Medium
order: 5
minutes: 25
tags: block bootstrap, long-run variance, standard error
refs: Künsch, H. R. (1989), The jackknife and the bootstrap for general stationary observations, Annals of Statistics 17(3); Politis, D. N. and Romano, J. P. (1992), A circular block-resampling procedure for stationary data, in Exploring the Limits of Bootstrap (Wiley)
---
Resampling single observations destroys the dependence in a time series, so the bootstrap standard error of its
mean comes out too small. The **moving-block bootstrap** resamples whole blocks of \(b\) consecutive values instead.
You usually run it by simulation. Here you compute its answer **exactly**, with no random numbers at all.

The series is \(x_0, \dots, x_{n-1}\) (list order) and the block length is \(b\), \(1 \le b \le n\).

- The blocks are \(B_i = (x_i, x_{i+1}, \dots, x_{i+b-1})\) for every start \(i = 0, 1, \dots, n - b\): there are
  \(N = n - b + 1\) of them, overlapping.
- A bootstrap series is made of \(k = \lceil n/b\rceil\) blocks whose starts are drawn **independently and uniformly**
  from the \(N\) starts, placed end to end, and **cut to the first \(n\) values** (so when \(b\) does not divide
  \(n\), only the first \(n - (k-1)b\) values of the last block are kept).
- \(\bar x^*\) is the average of the \(n\) values of the bootstrap series.

Return its exact mean and variance over the bootstrap distribution (all \(N^k\) equally likely choices of starts).

```
mbb_mean(xs: list, b: int) -> float        # E*[xbar*]
mbb_variance(xs: list, b: int) -> float    # Var*[xbar*]
```

Both return `None` if \(b > n\) (this covers the empty list).

### Example
```
mbb_mean([1, 2, 3, 4], 2)          -> 2.5
mbb_variance([1, 2, 3, 4], 2)      -> 0.3333333333333333     # block sums 3, 5, 7
mbb_mean([1, 2, 3, 4, 5], 2)       -> 2.9                    # not the sample mean 3
mbb_variance([1, 2, 3, 4, 5], 2)   -> 0.45
mbb_variance([1, 2, 3, 4, 5], 1)   -> 0.4                    # b = 1: the ordinary bootstrap
mbb_variance([0.3, -0.2, 0.5], 3)  -> 0.0                    # one block, always the original series
```

In the third line, \(x_4 = 5\) appears in only one of the four blocks while \(x_1\) appears in two, so the bootstrap
world is centred below the sample mean.

### Follow-up: wrap the series around a circle
The **circular block bootstrap** treats the series as a circle: there are \(N = n\) starts, and block \(i\) is
\(x_i, x_{(i+1) \bmod n}, \dots, x_{(i+b-1) \bmod n}\). Everything else is as above. Return \(\mathrm{Var}^*[\bar x^*]\).

```
cbb_variance(xs: list, b: int) -> float
```

```
cbb_variance([1, 2, 3, 4, 5], 2)   -> 0.4
cbb_variance([1, 2, 3, 4], 2)      -> 0.25
```

When \(b\) divides \(n\), \(n\,\mathrm{Var}^*\) turns out to be a familiar long-run variance estimator. Which one?

### Constraints
- \(0 \le n \le 10^5\), \(1 \le b\), \(|x_t| \le 10^7\). The whole call must be \(O(n)\): one test has
  \(n = 10^5\) and \(b = 50\), and enumerating \(N^k\) resamples is out of the question for anything but toy inputs.
- One test series sits at a level of about \(10^6\) with variation of about 0.01, so
  \(E[S^2] - (E[S])^2\) computed on the raw values loses most of its digits.
- Checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-15}\) near zero).

### What the interviewer is probing
- Can you write the bootstrap mean as a sum of independent block contributions and get its moments without
  simulating?
- Do you see that the moving-block bootstrap is not centred at \(\bar x\), and why the circular version is?
- Can you connect the block bootstrap variance to a kernel long-run variance estimator, and say what \(b\) is
  playing the role of?
