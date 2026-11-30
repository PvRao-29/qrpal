### The idea
Every static bound on option prices is one sentence: if a portfolio pays at least zero in every state, it cannot
cost less than zero today. Pick the right portfolio (a single option against the stock or a bond, a vertical
spread, a butterfly) and each condition falls out. None of them needs a model, so a quote that breaks one is free
money, not a modelling disagreement.

### Derivation
- **Bounds.** A call pays \(\ge 0\) and \(\ge S_T - K\), so \(C \ge \max(Se^{-qT} - Ke^{-rT}, 0)\); it pays \(\le S_T\), so
  \(C \le Se^{-qT}\). A put pays \(\le K\), so \(P \le Ke^{-rT}\).
- **Spreads.** Long \(K_1\), short \(K_2 > K_1\) calls pays between 0 and \(K_2 - K_1\), so
  \(0 \le C_1 - C_2 \le (K_2 - K_1)e^{-rT}\). Puts mirror this: \(0 \le P_2 - P_1 \le (K_2 - K_1)e^{-rT}\).
- **Butterflies.** With \(a = 1/(K_i - K_{i-1})\) and \(b = 1/(K_{i+1} - K_i)\), the portfolio
  \(a\,C_{i-1} - (a + b)\,C_i + b\,C_{i+1}\) pays a tent \(\ge 0\) peaking at \(K_i\); its price is the slope on the right
  minus the slope on the left, which must be \(\ge 0\): prices are convex in strike. If every adjacent triple is
  convex, the piecewise-linear interpolant is convex and so is every wider triple.

### Sanity checks
- A Black–Scholes chain (any vol, any strikes) passes every check: its prices are a discounted expectation of a
  convex payoff family.
- The butterfly price divided by the strike spacing approximates \(e^{-rT}\) times the risk-neutral density: a
  negative butterfly is a negative density.
- The slope \(-\partial C/\partial K\) is the discounted probability of finishing in the money, so it lies in
  \([0, e^{-rT}]\): exactly the spread conditions.

### Usual mistakes
- Testing convexity with \(C_{i-1} - 2C_i + C_{i+1}\) on unevenly spaced strikes.
- Comparing a call with \(S - K\) instead of \(Se^{-qT} - Ke^{-rT}\).
- Checking only monotonicity and forgetting that the spread also has an upper bound.
- Trusting mid prices: real violations of a few cents are usually inside the bid–ask spread.

### Follow-ups an interviewer asks next
- *Calendar arbitrage?* With no dividends, a call with a longer expiry is worth at least as much at the same
  strike; in general compare at the same forward moneyness (total implied variance non-decreasing in \(T\)).
- *Are these conditions sufficient?* For one expiry, bounds plus monotone plus convex (with the right limits) are
  enough for a risk-neutral distribution to exist that reprices the chain.
- *How would you clean a chain?* Project the prices onto the convex, monotone set (a small quadratic program),
  or fit an arbitrage-free parametrisation of the smile.
