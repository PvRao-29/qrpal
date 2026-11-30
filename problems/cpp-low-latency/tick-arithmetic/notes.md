### The idea
A decimal string is an exact rational number whose denominator is a power of ten. Pick one denominator that
covers every input (\(10^9\) here, because no input has more than 9 decimals) and each string becomes an
integer: the number of nanos. After that, everything is integer arithmetic, where "is this a multiple?" and
"round up" have exact answers. The only remaining danger is the size of intermediate products, and each one can
be bounded in advance.

### Derivation
**Parsing.** Read the digits before the point into `whole`, the digits after it into `frac`, count the
fraction digits \(d\), then pad: `frac * 10^(9 - d)`. The value is `whole * 10^9 + frac`, negated if there was a
`-`. With at most 9 digits on each side it is below \(10^{18} < 2^{63}\).

**`to_ticks`.** With \(P\) and \(T\) the nano counts of price and tick, the price is on the grid exactly when
\(P \bmod T = 0\), and then the answer is \(P / T\). C++ truncates toward zero, so for \(P = -3{,}500{,}000{,}000\)
and \(T = 500{,}000{,}000\) the remainder is 0 and the quotient is \(-7\). The sign does not matter for "is the
remainder zero".

**`notional_nanos`.** The answer is \(p \cdot q \cdot T\) with \(T \ge 1\). In 128 bits, \(|p \cdot q| \le 2^{126}\)
always fits. If \(p \cdot q\) is outside the `long long` range, so is the product with \(T\), so stop. Otherwise
\(|p \cdot q| \le 2^{63}\) and \(T < 2^{60}\), so the full product is below \(2^{123}\) and fits. Check its range.

**`fee_cents`.** In cents the fee is \(|N| \cdot b / 10^{11}\) (\(10^9\) nanos per unit, \(10^4\) bps per unit,
100 cents per unit), and rounding up is the integer identity \(\lceil x / y \rceil = \lfloor (x + y - 1) / y
\rfloor\) for \(x \ge 0\). Without `__int128`, split first: with \(N = 10^{11} h + r\),
\(\lceil N b / 10^{11} \rceil = h b + \lceil r b / 10^{11} \rceil\), and \(r b < 10^{15}\) fits easily.

### Sanity checks
- `to_ticks("101.25", "0.05")` is 2025, and 2025 ticks times 0.05 gives 101.25 back.
- Any non-zero notional costs at least one cent of fee when `bps > 0`, because the fee is rounded up.
- The largest `long long` is about \(9.2 \times 10^{18}\) nanos, that is 9.2 billion currency units: no single
  order is that large, which is why nanos in 64 bits is a reasonable choice. A fee computation still multiplies
  past it.

### Usual mistakes
- Converting with `std::stod` and dividing: 1.15 / 0.05 truncates to 22. Adding an epsilon and rounding works more
  often, but no epsilon is right for every magnitude: at \(10^{18}\) a `double` has no fractional digits at all.
- Losing the leading zeros of the fraction: `"1.05"` read as 1 and 5 instead of 1 and 05.
- `(-x)` when `x` is \(-2^{63}\): overflow, which is undefined behaviour.
- Rounding a fee half-up, or to nearest-even, when the rule says up.
- Range checks written after the overflowing multiplication: by then the damage is done (and the compiler may
  have assumed it could not happen).

### Follow-ups an interviewer asks next
- Round a limit price to the grid instead of rejecting it? (Toward the passive side: down for a buy, up for a
  sell, with a floor division that rounds toward minus infinity, not C++'s truncation.)
- Format ticks back to a string? (Multiply by the tick's nano count, then print the integer part, a point and the
  zero-padded fraction digits, with as many places as the tick size has.)
- Why not a decimal floating-point type? (C++ has none in the standard; fixed-point integers are faster and the
  scale is known per instrument.)
- What if the tick size changes with the price, as on some exchanges? (A table of price bands, each with its own
  tick; the tick count is then cumulative across bands.)
