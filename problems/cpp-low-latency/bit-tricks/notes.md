### The idea
An unsigned integer is a row of 64 bits, and a few operations act on all of them at once. Two identities do most
of the work. **`x - 1` flips the lowest 1 bit and every 0 below it**, so `x & (x - 1)` clears the lowest 1 bit
and `x & ~(x - 1)` keeps only it. **In two's complement `-x == ~x + 1`**, so `x & -x` also isolates the lowest
1 bit (for an unsigned `x` write `0 - x`, which is the same bits without a compiler warning). The rest of the
problem is edge cases: 0, the top bit, and sums that pass \(2^{64}\) and wrap.

### Derivation
- **`is_pow2`**: a power of two has exactly one 1 bit, so clearing it leaves 0: `x != 0 && (x & (x - 1)) == 0`.
  Without `x != 0`, zero passes, because `0 & (0 - 1)` is `0 & 0xFFFF...` = 0.
- **`popcount`**: the loop `while (x) { x &= x - 1; ++n; }` runs once per 1 bit (Kernighan). The branch-free
  version adds bits in pairs, then pairs of pairs: `x - ((x >> 1) & 0x5555...)` holds a 2-bit count in each
  pair, two more mask-and-add steps make 8-bit counts, and a multiply by `0x0101...01` adds all eight bytes into
  the top byte. Hardware has one instruction for it (`std::popcount` compiles to it where available).
- **`lowest_set_bit`**: isolate the bit with `x & (0 - x)`, then find its index with six halving tests (is it in
  the low 32 bits? the low 16 of those? ...). `std::countr_zero` is one instruction.
- **`next_pow2`**: take `y = x - 1`, copy its highest 1 bit into every lower position with
  `y |= y >> 1; y |= y >> 2; ... y |= y >> 32;` (after the step that shifts by \(k\), the leading one and the
  \(2k - 1\) bits below it are set), then `y + 1` is the next power of two. Subtracting 1 first makes a power of two map to itself.
  Two inputs break it: `x = 0` (then `y` wraps to all ones and the answer comes out 0) and \(x > 2^{63}\) (the
  answer \(2^{64}\) wraps to 0). Handle both before the formula.
- **`align_up`**: with `m = a - 1` (the low bits), `(x + m) & ~m` rounds up to a multiple of `a`. It wraps when
  \(x + m \ge 2^{64}\), and the wrapped result is a small, wrong number. Test `x > UINT64_MAX - m` first: in that
  case the answer is `x` itself if `x` is already aligned, and does not fit otherwise.
- **`next_set`**: `words[from / 64] & (~0ULL << (from % 64))` drops the bits below `from`; if that is zero, move to
  the next word until one is non-zero; the answer is `64 * word + countr_zero(bits)`.

### Sanity checks
- `next_pow2(2^63)` is \(2^{63}\) and `next_pow2(2^63 + 1)` does not fit: the boundary sits exactly at the top bit.
- `popcount(x) == 1` is the same test as `is_pow2(x)`.
- `align_up(x, a) - x` is always below `a`, and `align_up(x, a) & (a - 1)` is 0.
- In the checked build here, `std::bit_ceil(2^63 + 1)` does not return garbage: libc++ stops the test, because
  the call breaks its precondition. Measured on this machine; other standard libraries may just return 0.

### Usual mistakes
- Shifting by 64. `x >> 64` and `1ULL << 64` are undefined behaviour, not 0. In `next_set`, `from % 64` is at
  most 63, so `~0ULL << (from % 64)` is always defined.
- `1 << 40`: the literal `1` is an `int`, so the shift overflows 32 bits. Write `1ULL << 40`.
- Writing `-x` on an unsigned value and getting a sign-conversion warning, or doing the trick on a signed
  `long long`, where `-LLONG_MIN` overflows.
- Forgetting that `next_pow2(0)` should be 1, or that `align_up` can wrap.
- Scanning `next_set` one bit at a time: correct, but 64 times more loop iterations than one test per word.

### Follow-ups an interviewer asks next
- `x % n` for a power-of-two `n`? (`x & (n - 1)`, for unsigned `x`. For a negative signed `x`, `%` gives a negative
  remainder and the mask does not, so they disagree.)
- Index of the highest set bit? (`63 - countl_zero(x)` for `x != 0`, which is \(\lfloor \log_2 x \rfloor\); the
  bucket index of a log-scale latency histogram starts from it.)
- Round down to a multiple of `a`? (`x & ~(a - 1)`: it cannot overflow.)
- Iterate over the set bits of a mask? (`while (m) { int i = countr_zero(m); ...; m &= m - 1; }`: one pass per
  set bit, not per bit position.)
