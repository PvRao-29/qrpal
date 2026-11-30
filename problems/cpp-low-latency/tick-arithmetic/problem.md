---
title: Prices as Integer Ticks
difficulty: Easy
order: 3
minutes: 20
language: cpp
tags: integer arithmetic, prices, integer overflow
---
Every exchange quotes an instrument on a **tick grid**: a share at multiples of 0.01, an index future at multiples
of 0.25, a currency pair at multiples of 0.00001. Trading code therefore stores a price as a whole number of ticks
in a `long long`. Prices then compare exactly, key a hash map or index an array, and add and subtract without
error. A `double` cannot do this. Most decimals have no exact binary form, so arithmetic drifts:

```cpp
1.15 / 0.05          // 22.999999999999996, and (long long)(1.15 / 0.05) is 22, not 23
0.1 + 0.2 == 0.3     // false
```

and above \(2^{53}\) a `double` cannot even hold every integer. A book keyed by `double` prices ends up with two
levels for one price, and a strategy that rounds the wrong way sends an order the exchange rejects.

This problem builds the conversions at the edge of the system, where a price arrives as text (a config file, a
FIX message, a log) and leaves as money.

```cpp
#include <optional>
#include <string>

std::optional<long long> to_ticks(const std::string& price, const std::string& tick_size);
```

**`to_ticks(price, tick_size)`** returns the price as a number of ticks, or `std::nullopt` if the price is not a
whole multiple of the tick size. Both arguments are decimal strings:

- `price` is an optional `-`, then 1 to 9 digits, then optionally a `.` followed by 1 to 9 digits:
  `"101.25"`, `"-3.5"`, `"100"`, `"0.000000001"`, `"007.10"`. Leading and trailing zeros are allowed.
- `tick_size` has the same form without the sign, and its value is greater than 0: `"0.05"`, `"0.25"`, `"1"`,
  `"5"`, `"0.0001"`.
- The inputs always have this form: you do not need to reject malformed text.

Do it without floating point. One clean way: read each string as an exact integer count of \(10^{-9}\) units
("nanos": `"101.25"` is \(101\,250\,000\,000\)), then divide. With at most 9 digits on each side of the point,
every such count is below \(10^{18}\) and fits in a `long long`.

### Example

```cpp
to_ticks("101.25", "0.05");    // 2025
to_ticks("101.27", "0.05");    // std::nullopt     not on the 0.05 grid
to_ticks("1.15", "0.05");      // 23               (the double division above says 22.999...)
to_ticks("100", "0.25");       // 400
to_ticks("-3.5", "0.5");       // -7
to_ticks("1.10", "0.1");       // 11               trailing zeros do not matter
to_ticks("125", "5");          // 25               a tick can be larger than 1
```

### Follow-up: notional and fees
Two more functions turn ticks back into money, still in integers. Money is counted in nanos of the currency
(\(10^{-9}\) units, the fixed-point scale several market-data formats use) and fees in whole cents.

```cpp
std::optional<long long> notional_nanos(long long price_ticks, long long qty, const std::string& tick_size);
long long fee_cents(long long notional_nanos, long long bps);
```

- **`notional_nanos(price_ticks, qty, tick_size)`** is the exact value of \(\text{price\_ticks} \times
  \text{tick\_size} \times \text{qty}\) in nanos. It is `std::nullopt` if that value does not fit in a
  `long long` (below \(-2^{63}\) or above \(2^{63} - 1\)): a wrapped-around notional is far more dangerous than no
  notional, because a risk check would accept it. `price_ticks` is any `long long` (negative prices exist, for
  spreads and some futures); `qty` is from 0 to \(2^{63} - 1\).
- **`fee_cents(notional_nanos, bps)`** is a fee of `bps` basis points (1 bp = 0.01% = 1/10,000) on the absolute
  value of the notional, in cents, **rounded up** to the next whole cent: a fee is never under-charged. `bps` is
  from 0 to 10,000. The fee is never negative.

```cpp
notional_nanos(2025, 300, "0.05");    // 30375000000000     101.25 x 300 = 30,375.00
notional_nanos(-7, 2, "0.5");         // -7000000000        -3.50 x 2 = -7.00
fee_cents(30375000000000, 2);         // 608                30,375 x 0.0002 = 6.075, i.e. 607.5 cents, rounded up
fee_cents(1000000000, 1);             // 1                  1.00 x 0.0001 = 0.0001: a hundredth of a cent, rounded up
```

Mind the intermediate values. \(|\text{notional}| \times \text{bps}\) can reach about \(9.2 \times 10^{22}\),
far past the `long long` limit of about \(9.2 \times 10^{18}\), even though the final fee is small. Either do
that step in `__int128` (a 128-bit integer that GCC and Clang provide as an extension; it is allowed here), or
split the notional into a quotient and a remainder first. And remember that \(-2^{63}\) has no positive
`long long` counterpart, so `-notional` itself can overflow.

### Constraints
- Return values compare exactly: there is no tolerance, because there is no rounding except the stated one.
- In C++, `/` and `%` on negative integers truncate toward zero: `-7 / 2 == -3` and `-7 % 2 == -1`. That is
  what you want for "is this a multiple?" (the remainder is 0 or it is not), but not for rounding.
- Signed overflow in C++ is undefined behaviour, and the checked build used for grading does not catch it: a
  computation that overflows usually just returns a wrong number. Check before you multiply.
- Standard library only (`<string>`, `<optional>`, `<climits>`), plus `__int128` if you want it.

### What the interviewer is probing
- Do you know why prices are integers, and can you show a concrete `double` failure?
- Can you parse a decimal exactly, keeping track of where the point was?
- Do you see where an intermediate value overflows, and know two ways around it?
- Do you state the rounding rule (and the sign convention) instead of leaving it to the hardware?
