## Why this matters
Even at firms that never quote an option, derivatives are the language of risk: volatility is traded and hedged,
signals are built from implied vols and skews, and every pricing model is a statement about distributions. A
quant researcher is expected to price simple claims by no-arbitrage in their head, to know Black–Scholes and its
Greeks cold, to explain where a hedged book's P&L comes from, and to implement the standard numerical methods
without falling into their numerical traps.

## From zero

**No-arbitrage.** If two portfolios pay the same in every state at \(T\), they cost the same today. A long call and a
short put with the same strike pay \(S_T - K\) whatever happens, as do \(e^{-qT}\) shares (dividends reinvested) and a
loan of \(Ke^{-rT}\). So \(C - P = Se^{-qT} - Ke^{-rT}\), for any model. Example: \(S = 100\), \(K = 100\), \(r = q = 0\): the ATM
call and put cost the same.

**Static bounds.** A payoff that is never negative cannot have a negative price. Applied to spreads and
butterflies, call prices must fall as the strike rises, by at most \(e^{-rT}\) per unit of strike, and must be
convex in the strike.

**Replication and the risk-neutral measure.** In a one-period model where the stock goes to \(uS\) or \(dS\), any
payoff is copied by \(\Delta\) shares and some cash. The cost of the copy can be rewritten as a discounted expectation
under a probability \(q\) that makes the stock grow like the bond: \(q = (e^{r\,dt} - d)/(u - d)\). The real-world
probability never appears. Example: \(u = 1.2\), \(d = 0.8\), \(r = 0\): \(q = \tfrac12\), and a call struck at 100 on a stock at
100 is worth \(\tfrac12 \times 20 = 10\).

**Black–Scholes.** Let the steps shrink and the stock becomes a geometric Brownian motion; under the risk-neutral
measure \(\ln S_T\) is normal with mean \(\ln S + (r - q - \tfrac12\sigma^2)T\) and variance \(\sigma^2T\). Then
\(C = Se^{-qT}\Phi(d_1) - Ke^{-rT}\Phi(d_2)\). \(\Phi(d_2)\) is the risk-neutral probability of finishing in the money;
\(Se^{-qT}\Phi(d_1)\) is the value of receiving the stock in that event. The same price solves the PDE
\(V_t + (r - q)SV_S + \tfrac12\sigma^2S^2V_{SS} = rV\).

**Greeks.** Delta \(\partial V/\partial S\) is the hedge ratio; gamma \(\partial^2V/\partial S^2\) is how fast it goes stale; vega is the
sensitivity to \(\sigma\); theta is the decay as time passes. The PDE ties them: for a delta-hedged position,
\(\Theta \approx -\tfrac12\sigma^2S^2\Gamma\) (plus financing). Long gamma means paying theta.

**Implied volatility and the surface.** Markets quote the \(\sigma\) that makes Black–Scholes match the price. If the
model were right that number would be the same for all strikes and maturities. It is not: the smile and the term
structure are the market's correction to the lognormal. Variance, not volatility, adds over time: \(\sigma_T^2T\) is
the total variance to \(T\).

**Numerical methods.** Trees (backward induction on a lattice), finite differences (solving the PDE on a grid),
Monte Carlo (averaging simulated payoffs) and Fourier inversion (from a characteristic function to a price). Each
has a known error law and a known way to fail.

## The moves
1. **Find the replicating portfolio** before reaching for a model: parity, spreads, butterflies, strips of options.
2. **Change numeraire** when a payoff is naturally measured in some asset: an exchange option is a call in units of
   the second asset; a quanto shifts the drift by a covariance.
3. **Differentiate in the strike**: \(-\partial C/\partial K\) is a digital, \(\partial^2 C/\partial K^2\) is the density.
4. **Think in variance**: add variances over time, read hedging P&L as variance sold minus variance realised,
   weighted by dollar gamma.
5. **Work backwards** for early exercise: compare exercise now with the value of continuing at every node.
6. **Check against a limit**: zero vol gives the discounted forward intrinsic value, one fixing gives a vanilla,
   a far barrier gives the vanilla, flat vol gives a flat local vol.
7. **Keep tails in the tail**: compute \(\Phi(-x)\) with `erfc`, never \(1 - \Phi(x)\); rewrite differences of nearly
   equal quantities before computing them.

## Worked example
*Price an at-the-money-forward straddle (a call plus a put struck at \(F = Se^{(r-q)T}\)) and find a rule of thumb.*

At \(K = F\) the two \(d\)'s are symmetric: \(d_1 = \tfrac12\sigma\sqrt T\), \(d_2 = -\tfrac12\sigma\sqrt T\). Using parity, \(C = P\) at the
forward strike, and

$$C = e^{-rT}F\big(\Phi(\tfrac12\sigma\sqrt T) - \Phi(-\tfrac12\sigma\sqrt T)\big) = e^{-rT}F\big(2\Phi(\tfrac12\sigma\sqrt T) - 1\big).$$

For small \(x\), \(2\Phi(x) - 1 \approx 2x\varphi(0) = x\sqrt{2/\pi}\), so \(C \approx e^{-rT}F\sigma\sqrt T/\sqrt{2\pi} \approx 0.4\,e^{-rT}F\sigma\sqrt T\), and the
straddle is about \(0.8\,e^{-rT}F\sigma\sqrt T\). With \(F = 100\), \(\sigma = 20\%\), \(T = 1\), \(r = 0\): exact \(100(2\Phi(0.1) - 1) = 7.966\) for the call,
approximation 7.979. The straddle's payoff is \(|S_T - F|\), so the rule also says the expected absolute move is about
0.8 standard deviations, which is \(E|Z| = \sqrt{2/\pi}\) for a normal. Its delta is \(e^{-qT}(2\Phi(d_1) - 1) \approx 0\): an ATM
straddle is a pure volatility position.

## Common traps
- Holding one share instead of \(e^{-qT}\) shares in a parity trade; discounting with \(1 + rT\) when rates are
  continuous.
- Using \(\Phi(d_1)\) as the probability of exercise. It is the delta; the probability is \(\Phi(d_2)\).
- Vega per vol point or theta per day when the convention is per unit and per year (or the reverse).
- Hedging delta first and then adding options that bring their own delta.
- Adding vols instead of variances across time or across independent sources.
- Trusting a tree or a grid from one resolution: CRR prices zig-zag with \(n\); check convergence with two grids.
- Plain Newton for implied vol, \(1 - \Phi\) in the tails, and the principal complex logarithm in the wrong form of
  the Heston characteristic function.

## Reading plan
1. Zhou, *A Practical Guide to Quantitative Finance Interviews*, ch. 6.1 (Option Pricing): price direction, put–call
   parity, American versus European, the Black–Scholes equation and formula. Then the Easy problems.
2. Zhou, ch. 6.2 (The Greeks): delta, gamma, theta, vega, with the hedging intuition. Then the Greeks, hedging and
   implied-vol problems.
3. Zhou, ch. 6.3 (Option Portfolios and Exotic Options): spreads, straddles, binary and exchange options; and
   ch. 6.4 (Forward and futures).
4. Zhou, ch. 5.4 (Brownian Motion and Stochastic Calculus) for first-passage times and Itô's lemma, before the
   barrier and variance-swap problems.
5. Zhou, ch. 7.3 (Numerical Methods: Monte Carlo simulation, finite difference method), before the Monte Carlo,
   Crank–Nicolson and Longstaff–Schwartz problems.
