---
title: Kelly Sizing
difficulty: Medium
order: 12
minutes: 25
tags: kelly criterion, log utility, position sizing
refs: Max Dama on Automated Trading, §6.1 (Single Strategy Allocation), §6.4 (Empirical Kelly Code), §6.5 (Kelly and Markowitz)
---
You can make the same favourable bet over and over, each time risking a fixed fraction \(f\) of your current
wealth. The **Kelly criterion** chooses the \(f\) that maximises the long-run growth rate of wealth, which is the
expected logarithm of the factor your wealth is multiplied by in one round. Derive it in three settings.

**Binary bet.** You stake a fraction \(f\) of your wealth, \(0 \le f \le 1\). With probability \(p\) you win \(b\)
times the stake; otherwise you lose the stake. Wealth is multiplied by \(1 + f b\) or by \(1 - f\).

```
kelly_binary(p: float, b: float) -> float
```

**Two-outcome return.** An asset returns \(+\text{gain}\) with probability \(p\) and \(-\text{loss}\) otherwise
(`gain` and `loss` are both given as positive numbers). Holding a fraction \(f\) of your wealth in it multiplies
wealth by \(1 + f \cdot \text{gain}\) or by \(1 - f \cdot \text{loss}\). Here \(f\) may be larger than 1 (leverage).

```
kelly_two_outcome(p: float, gain: float, loss: float) -> float
```

In both of these you cannot take the other side of the bet: if the optimal fraction would be negative, return 0.0.

**Continuous.** Wealth follows \(dW / W = f\,(\mu\,dt + \sigma\,dB_t)\): you hold a constant fraction \(f\) of your
wealth in an asset whose excess return has drift \(\mu\) and volatility \(\sigma\) per unit time. Return the \(f\) that
maximises the growth rate of \(E[\log W]\). Shorting is allowed here, so the answer may be negative.

```
kelly_continuous(mu: float, sigma: float) -> float
```

### Example
```
kelly_binary(0.6, 1.0)           -> 0.2          # even odds
kelly_binary(0.9, 2.0)           -> 0.85
kelly_two_outcome(5/6, 1.0, 4.0) -> 0.0416666... # roll a die: +1 on five faces, -4 on a six
kelly_continuous(0.08, 0.2)      -> 2.0
```

### Follow-up: Kelly from a backtest
No distribution is given, only the per-period returns of a backtest. Treat the observed returns
\(r_1, \dots, r_n\) as equally likely outcomes of the next period and return the fraction \(f \ge 0\) that maximises

$$g(f) = \frac{1}{n}\sum_{i=1}^{n} \log(1 + f\,r_i).$$

Apply these rules in order:

1. If the mean return is \(\le 0\), return 0.0.
2. Otherwise, if no return is negative, return `None`: more leverage is always better and there is no maximum.
3. Otherwise the maximiser is unique and lies strictly between 0 and \(1 / |\min_i r_i|\), the leverage at which
   the worst observed period wipes you out. There is no closed form in general. Find it numerically.

```
empirical_kelly(returns: list) -> float
```

```
empirical_kelly([1, 1, 1, 1, 1, -4]) -> 0.0416666...   # the die again
empirical_kelly([0.02, 0.01])        -> None
```

### Constraints
- \(0 \le p \le 1\) for `kelly_binary` and \(0 \le p < 1\) for `kelly_two_outcome`; `b`, `gain`, `loss`,
  `sigma` \(> 0\).
- `empirical_kelly`: \(1 \le n \le 10^4\) returns of any size and sign.
- The three closed forms are checked to a relative tolerance of \(10^{-9}\), `empirical_kelly` to \(10^{-6}\).

### What the interviewer is probing
- Do you maximise expected log wealth and differentiate, instead of reciting \(2p - 1\)?
- Can you move between the discrete formula and \(\mu / \sigma^2\), and say when the Gaussian shortcut misleads?
- Do you know the shape of the growth curve: why betting twice Kelly is far worse than betting half?
