### The idea
One cost falls with time and the other rises with it, so their sum has a single minimum, at the point where
waiting a little longer saves exactly as much impact as it loses in alpha.

### Derivation
\(f(T) = a/T + bT\) has \(f'(T) = -a/T^2 + b\), which is zero at

$$T^* = \sqrt{a/b}, \qquad f(T^*) = \sqrt{ab} + \sqrt{ab} = 2\sqrt{ab},$$

and \(f'' = 2a/T^3 > 0\), so it is a minimum. (AM-GM gives the same thing: \(a/T + bT \ge 2\sqrt{ab}\), with
equality when the two terms are equal.)

Measured curves: add them and take the first position of the minimum.

Exponent: \(\log(\text{impact}) = \log c + \beta \log(\text{size})\), so with \(x = \log(\text{size})\) and
\(y = \log(\text{impact})\),

$$\hat\beta = \frac{\sum (x_i - \bar x)(y_i - \bar y)}{\sum (x_i - \bar x)^2}.$$

### Sanity checks
- At the optimum, impact equals alpha loss. If your measured costs are lopsided you are trading too fast or
  too slow.
- Alpha that decays four times faster: trade twice as fast and pay twice as much.
- Where \(a\) and \(b\) come from: buying \(Q\) at a steady rate with impact proportional to the rate costs
  \(\eta Q^2/T\), and a price drifting at \(\alpha\) per unit time costs \(\alpha Q T/2\). Then
  \(T^* = \sqrt{2\eta Q/\alpha}\) and the shortfall is \(Q\sqrt{2\eta\alpha Q} \propto Q^{3/2}\).
- With two points the slope is \(\ln(y_2/y_1)/\ln(x_2/x_1)\): \(\ln 25/\ln 400 \approx 0.54\) in the example.

### Usual mistakes
- \(T^* = a/b\) (no square root), or a minimum of \(\sqrt{ab}\) (there are two equal terms).
- A 0-based position, or the last minimiser instead of the first.
- Regressing impact on size without logs, or \(\log(\text{size})\) on \(\log(\text{impact})\).

### Follow-ups an interviewer asks next
- **Where does capacity come from?** Profit is roughly edge \(\times Q\) minus a shortfall growing like
  \(Q^{3/2}\), so it peaks at a finite size. Once the minimum shortfall exceeds the alpha, the best trade is none.
- **TWAP or VWAP?** Both slice the order to cut the participation rate. TWAP trades equal amounts per unit of
  time; VWAP follows the expected volume, so its participation rate stays level.
- **How do you estimate the two curves separately?** Alpha loss from the price path after signals you did not
  trade; impact from the names you did trade, after subtracting that baseline.
- **Why is impact concave?** Liquidity refills while you trade, and each extra share tells the market less.
