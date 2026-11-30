---
title: Volatility and the Drag on Growth
difficulty: Easy
order: 2
minutes: 10
tags: volatility, compounding, geometric mean
refs: Max Dama on Automated Trading, §6.1 (Single Strategy Allocation: how compounded PnL bends with leverage); Palomar, Backtesting Portfolios (Backtesting Statistics: General characteristics: leverage)
---
Volatility is the standard deviation of returns, quoted per year. Given one return per period, return the
annualised volatility

$$\sigma_{\text{ann}} = s\,\sqrt{P},$$

where \(s\) is the **sample** standard deviation of the returns (divide the sum of squared deviations from the
mean by \(n - 1\)) and \(P\) is `periods_per_year`. Return `None` if there are fewer than 2 returns. If all the
returns are equal the answer is 0.0.

```
annual_vol(returns: list, periods_per_year: float) -> float
```

### Example
```
annual_vol([0.02, -0.01, 0.03, 0.0, 0.01], 12) -> 0.05477225...   # s^2 = 0.001 / 4, times 12, square root
annual_vol([0.01, 0.02, 0.03], 252)            -> 0.15874507...   # s = 0.01, times sqrt(252)
annual_vol([0.01], 252)                        -> None
```

### Follow-up: what volatility costs you
Volatility is not only risk. It also lowers the rate at which money compounds.

**Up, then down.** An account gains a fraction \(x\) and then loses the same fraction \(x\) (0.1 means +10% then
-10%). Return the net return over the two periods.

```
up_down_net(x: float) -> float
```

**Geometric mean return.** The constant per-period return that compounds to the same final equity as the given
returns: \(g\) solves \((1 + g)^n = \prod_t (1 + r_t)\). Return `None` if the list is empty or any return is
\(\le -1\) (the account was wiped out).

```
geometric_mean_return(returns: list) -> float
```

**The approximation.** For small returns the geometric mean is close to the arithmetic mean minus half the
variance. Return that estimate, given a per-period mean and standard deviation:

$$g \approx \text{mean} - \tfrac12\,\text{sd}^2.$$

```
drag_estimate(mean: float, sd: float) -> float
```

```
up_down_net(0.1)                     -> -0.01
geometric_mean_return([0.06, -0.04]) -> 0.00876161...   # sqrt(1.06 * 0.96) - 1
drag_estimate(0.01, 0.05)            -> 0.00875
```
The last two lines describe the same strategy: returns that alternate between \(+6\%\) and \(-4\%\) have mean
\(0.01\) and standard deviation \(0.05\) (as a two-point distribution). The visible tests pair an exact geometric
mean with its estimate several times, at 1x, 4x, 8x and 10x leverage (leverage \(L\) multiplies every return, so
the mean and the sd, by \(L\)). Compare the pairs to see how good the estimate is and where it breaks.

### Constraints
- \(0 \le n \le 10^4\) returns; `periods_per_year` \(> 0\); \(0 \le x \le 1\); `sd` \(\ge 0\). Some tests use a tiny
  \(x\) (down to \(10^{-6}\)): simplify the net return before you compute it, or floating-point cancellation eats
  its digits.
- Arithmetic mean and sample standard deviation in `annual_vol`: no compounding there.
- Floats are checked to a relative tolerance of \(10^{-9}\) (and an absolute tolerance of \(10^{-12}\) for
  answers that are zero).

### What the interviewer is probing
- Do you know the conventions for volatility: sample standard deviation, scaled by \(\sqrt{P}\) and not \(P\)?
- Can you explain why a strategy with a positive average return can still lose money?
- Do you see that leverage scales the average return linearly but the drag quadratically?
