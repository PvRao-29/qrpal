---
title: Risk-Neutral Densities from Call Prices
difficulty: Medium
order: 14
minutes: 20
tags: risk-neutral density, finite differences, static replication
---
A call price is a discounted integral of the payoff against the risk-neutral density, and its payoff \((S_T - K)^+\)
has a second derivative in \(K\) that is a point mass at \(S_T\). Differentiate the call price twice in the strike and
the expectation hands you the density itself. With quotes at a finite set of strikes, the derivatives become
divided differences, and the market's full distribution falls out of a row of numbers.

You get European call prices \(C_0, \dots, C_{n-1}\) on one stock, all with expiry \(T\), at strictly increasing (not
necessarily evenly spaced) strikes \(K_0 < \dots < K_{n-1}\); \(r\) is continuously compounded. For each **interior**
strike \(K_i\) (\(i = 1, \dots, n - 2\)), fit the quadratic through the three points
\((K_{i-1}, C_{i-1}), (K_i, C_i), (K_{i+1}, C_{i+1})\) and use its derivatives at \(K_i\):

- the density estimate \(f_i = e^{rT}\,C''(K_i)\);
- the tail estimate \(Q(S_T > K_i) \approx -e^{rT}\,C'(K_i)\).

```
rn_density(strikes: list, calls: list, r: float, T: float) -> list    # [f_1, ..., f_{n-2}]
rn_tail(strikes: list, calls: list, r: float, T: float) -> list       # [Q_1, ..., Q_{n-2}]
```

Both return `[]` when there are fewer than three strikes. Negative densities are returned as they are (they
signal an arbitrage in the quotes).

### Example
```
rn_density([90, 100, 110], [12.0, 5.0, 1.0], 0, 1)     -> [0.03]           # slopes -0.7, -0.4: 0.3 / 10
rn_tail([90, 100, 110], [12.0, 5.0, 1.0], 0, 1)        -> [0.55]
rn_density([80, 100, 105], [22.0, 6.0, 4.0], 0.05, 2)  -> [0.0353654693...]
```

### Follow-up: pricing with the density
The butterfly that peaks at \(K_i\) is worth \(e^{-rT}f_i\,w_i\) with \(w_i = (K_{i+1} - K_{i-1})/2\) of probability mass. Price a
European payoff \(g(S_T)\) as \(e^{-rT}\sum_i g(K_i)\,f_i\,w_i\) over the interior strikes, where `values[j]` is
\(g(K_{j+1})\).

```
price_payoff(strikes, calls, r, T, values) -> float
```

### Constraints
- \(3 \le n \le 400\) (or fewer for the empty case), strikes in \([1, 10^4]\) with neighbouring strikes at least
  \(10^{-3}\) of the strike apart; \(|r| \le 0.1\), \(0 < T \le 5\).
- Answers are compared with a relative tolerance of \(10^{-7}\) and an absolute tolerance of \(10^{-10}\).

### What the interviewer is probing
- Can you derive \(\partial^2C/\partial K^2 = e^{-rT}f(K)\) (Breeden–Litzenberger) and \(\partial C/\partial K = -e^{-rT}Q(S_T > K)\)?
- Do you use divided differences for uneven strikes, not \((C_{i-1} - 2C_i + C_{i+1})/h^2\)?
- Do you see the link to butterflies, and that a negative density estimate is an arbitrage, not a modelling quirk?
