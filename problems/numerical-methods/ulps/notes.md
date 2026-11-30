### The idea
The bit pattern of a positive double, read as a 64-bit integer, is a monotone counter of doubles: the exponent
field sits above the fraction field, so incrementing the integer carries from the fraction into the exponent
exactly when the number crosses a power of two. That single fact gives the next double, the ulp and the ulp
distance. Negative doubles are stored as sign and magnitude, so map them to minus their magnitude's pattern; both
zeros then map to 0.

### Derivation
A normal double is \((-1)^s \times 1.f \times 2^{E}\) with a 52-bit fraction \(f\) and the stored exponent
\(E + 1023\) in 11 bits. Subnormals have stored exponent 0 and value \(0.f \times 2^{-1022}\). For \(x \ge 0\):

- `bits(x) + 1` is the next double: within a binade it adds \(2^{E - 52}\); at the top of a binade the fraction
  rolls over to 0 and the exponent goes up by 1, which is exactly the next power of two.
- Define the ordinal \(k(x) = \text{bits}(x)\) for \(x \ge +0\) and \(k(x) = -(\text{bits}(x) \wedge
  (2^{63} - 1))\) for \(x \le -0\). Then \(k\) is strictly increasing on the doubles (with both zeros at 0),
  `next_up(x)` has ordinal \(k(x) + 1\) and `ulp_distance(a, b)` \(= |k(a) - k(b)|\).
- `ulp(x)` \(= \text{next\_up}(|x|) - |x|\), which is \(2^{E - 52}\) for a normal number and \(2^{-1074}\) for a
  subnormal. The subtraction is exact.

**Rounding up.** \(y = p / q\) is the nearest double to \(p/q\). If its exact value `Fraction(y)` is below
\(p/q\), the next double up is the smallest one above \(p/q\) (nearest rounding never skips a double).

### Sanity checks
- Between 1 and 2: \(2^{52} \approx 4.5 \times 10^{15}\) doubles. Between 0 and 1: \(1023 \times 2^{52}\), nearly
  half of all positive doubles.
- `ulp(1e16)` is 2: above \(2^{53} \approx 9.007 \times 10^{15}\) the doubles are even integers, so a float counter
  stops counting there.
- Machine epsilon \(2^{-52}\) is `ulp(1.0)`; the unit roundoff, the largest relative error of one rounding, is half
  of it, \(2^{-53} \approx 1.1 \times 10^{-16}\).
- `0.1 + 0.2` is one ulp above `0.3`, which is why `0.1 + 0.2 == 0.3` is False.

### Usual mistakes
- `x + 2**-52` or `x * (1 + 2**-52)`: right only near 1 (and the multiplication overshoots for most mantissas).
- Incrementing the pattern of a negative number: that moves it **away** from zero.
- Forgetting \(-0.0\): its pattern is \(2^{63}\), and adding 1 to it gives \(-5 \times 10^{-324}\).
- Counting the distance between a negative and a positive number by subtracting raw signed patterns.
- Comparing floats with an absolute tolerance only: \(10^{-12}\) is a billion ulps at 1 and less than one ulp at
  \(10^{5}\).

### Follow-ups an interviewer asks next
- How do you compare two floats? (Within a relative tolerance plus an absolute floor near zero, or within a
  number of ulps; never with `==` unless the computation is exact.)
- When is a floating-point subtraction exact? (Sterbenz: if \(b/2 \le a \le 2b\).)
- Why are prices often stored as integer ticks? (Every tick count is exact, sums of ticks are exact, and two
  equal prices compare equal; \(0.1 + 0.2\) is not \(0.3\).)
- What about float32? (24-bit significand: epsilon \(1.2 \times 10^{-7}\), and a float32 counter stops at
  \(2^{24} \approx 1.7 \times 10^7\).)
