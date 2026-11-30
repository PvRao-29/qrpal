---
title: The Insider and the Market Maker
difficulty: Hard
order: 15
minutes: 50
tags: kyle model, price impact, market making
concepts: market-making
---
An asset will be worth \(v \sim N(p_0, \Sigma_0)\). One **insider** knows \(v\). **Noise traders** submit a random
order \(u \sim N(0, \sigma_u^2)\), independent of \(v\). A competitive **market maker** sees only the total order flow
\(y = x + u\), where \(x\) is the insider's order, and sets the price \(p = E[v \mid y]\) (so they break even on
average). The insider chooses \(x\) to maximise expected profit \(E[(v - p)\,x]\), knowing how the market maker prices.

**Part 1: one auction.** Find the linear equilibrium: the insider trades \(x = \beta (v - p_0)\), the market maker
prices \(p = p_0 + \lambda y\), and each rule is optimal given the other. Return

```
kyle_one(var_v: float, var_u: float) -> dict
    # {"lambda": price impact, "beta": trading intensity, "posterior_var": Var(v | y), "profit": insider's E[profit]}
```

**Part 2: \(N\) auctions.** Trading now happens in \(N\) consecutive auctions. In auction \(n\) the noise order is
\(u_n \sim N(0, \sigma_u^2 / N)\) (independent; the total noise variance is still \(\sigma_u^2\)), the insider submits
\(x_n\), and the market maker, who has seen every past order flow, sets \(p_n = E[v \mid y_1, \dots, y_n]\). The insider
maximises the expected total profit \(\sum_n (v - p_n)x_n\), taking into account how today's trade moves future prices.
In the linear equilibrium \(x_n = \beta_n (v - p_{n-1})\) and \(p_n = p_{n-1} + \lambda_n y_n\). Return

```
kyle_auctions(var_v: float, var_u: float, N: int) -> dict
    # {"lambda": [lambda_1..lambda_N], "beta": [beta_1..beta_N],
    #  "var": [Sigma_1..Sigma_N] (Var(v | y_1..y_n)), "profit": insider's total expected profit}
```

The equilibrium is unique among linear equilibria in which the insider's problem is well posed at every auction
(the second-order condition \(\lambda_n(1 - \alpha_n\lambda_n) > 0\), where \(\alpha_n (v - p_n)^2 + \text{const}\) is the
insider's expected future profit after auction \(n\)). There is no closed form for \(N \ge 2\): set up the recursion
and solve it numerically, to the stated tolerance.

### Example
```
kyle_one(4, 9)              -> {"lambda": 0.3333333333, "beta": 1.5, "posterior_var": 2.0, "profit": 3.0}
kyle_auctions(4, 9, 1)      -> {"lambda": [0.3333333333], "beta": [1.5], "var": [2.0], "profit": 3.0}
kyle_auctions(4, 9, 2)["profit"]  -> 3.7233277026
```
With one auction, half of the insider's information ends up in the price, whatever the parameters.

### Constraints
- \(0.001 \le\) `var_v`, `var_u` \(\le 1000\); \(1 \le N \le 200\).
- Every number is checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you get Part 1 from the two conditions (the insider's first-order condition and the market maker's
  regression) and explain each answer: why price impact rises with \(\Sigma_0\) and falls with noise, why the insider
  hides behind exactly as much noise as there is?
- Can you write the insider's dynamic problem with a quadratic value function, derive the backward recursion, and
  see that the terminal condition sits at the end while the prior variance sits at the start (a two-point boundary
  problem, solved by shooting)?
- Do you know what happens as \(N \to \infty\): the insider's profit, how information enters the price, and what
  the market maker's break-even says about who pays for it?
