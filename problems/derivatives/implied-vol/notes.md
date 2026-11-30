### The idea
The Black–Scholes price is a continuous, strictly increasing function of \(\sigma\) (vega is positive), running from
the lower arbitrage bound at \(\sigma = 0\) to the upper bound as \(\sigma \to \infty\). So every price strictly between the
bounds has exactly one implied vol, and a robust solver only needs a bracket and a method that keeps it. The
numerical work is in the details: test the bounds first, invert the out-of-the-money option (which is pure time
value), and keep relative accuracy in the tails.

### Derivation
- Bounds: \(\sigma \to 0\) gives the discounted intrinsic value of the forward, \(\sigma \to \infty\) gives
  \(Se^{-qT}\) (call) or \(Ke^{-rT}\) (put). On or outside them: `None`.
- Parity converts a call price into a put price at the same strike, \(P = C - (Se^{-qT} - Ke^{-rT})\), with the same
  implied vol. Far out of the money \(C(\sigma)\) behaves like \(\exp(-d^2/2)\), which is extremely flat for small \(\sigma\)
  and steep later, so plain Newton on \(C\) from a central guess overshoots to a negative or huge \(\sigma\).
- Bisection on \(\ln\sigma\) over a bracket like \([10^{-4}, 50]\) needs about 50 halvings for full precision; Newton
  inside the bracket (falling back to bisection when a step leaves it) needs five.

### Sanity checks
- ATM: \(\sigma \approx C/(0.4\,Se^{-qT}\sqrt T)\) (Brenner–Subrahmanyam) is a good starting point.
- A deep-wing price of \(10^{-117}\) at \(K = 10S\) still pins \(\sigma\) to many digits: the price is extremely sensitive to
  \(\sigma\) there (relative vega \(\approx d^2/\sigma\)), so the inverse is well conditioned.
- In the money the opposite holds: the price is mostly intrinsic value, and a rounding error in the price is a
  large relative error in the time value.

### Usual mistakes
- Returning a number (often 0 or a huge vol) for a price below intrinsic, instead of flagging it.
- Newton without a safeguard: divergence when vega is tiny, negative \(\sigma\) after one step.
- \(1 - \Phi\) in the pricer: the wing price becomes exactly 0 and the solver sees a flat function.
- A fixed tolerance on the price difference: \(10^{-8}\) is a perfect fit for a price of \(10^{-40}\), whatever \(\sigma\) is.

### Follow-ups an interviewer asks next
- *Jäckel's "Let's be rational"?* A rational initial guess plus Householder steps on a transformed price gives
  full precision in two iterations everywhere.
- *Which side's vol do you quote when call and put disagree?* The out-of-the-money one: it is liquid and its
  price is all optionality; the gap is usually a wrong forward (dividends, borrow).
- *Normal vol?* The Bachelier call has no upper bound, so only the lower bound can fail; near the money
  \(\sigma_N \approx \sigma\sqrt{FK}\).
