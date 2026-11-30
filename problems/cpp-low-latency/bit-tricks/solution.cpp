// Bit tricks on 64-bit unsigned integers, written by hand (the <bit> header has library versions of most).
//
// is_pow2:         a power of two has exactly one 1 bit, and x & (x - 1) clears the lowest 1 bit, so the result is
//                  zero exactly when x had one bit. x == 0 is excluded separately.
// popcount:        the SWAR ("SIMD within a register") count: add neighbouring bits in pairs, then nibbles, then
//                  bytes, then sum the eight byte counts with one multiply. No loop, no branch.
// lowest_set_bit:  x & (0 - x) isolates the lowest 1 bit (two's complement: -x = ~x + 1); its index is found by
//                  binary search on the halves of the word, six steps.
// next_pow2:       smear the highest 1 bit of x - 1 into every lower position, then add 1. x == 0 and x > 2^63
//                  are the two inputs for which that formula wraps around, and are handled first.
// align_up:        for a power of two a, (x + a - 1) & ~(a - 1) rounds up; the sum can wrap past 2^64, which is
//                  checked before it is formed.
// next_set:        mask the bits below `from` off the first word, then skip whole zero words.
//
// Time O(1) for each scalar function; next_set is O(number of words scanned). No allocation anywhere.
#include <cstddef>
#include <cstdint>
#include <optional>
#include <vector>

bool is_pow2(std::uint64_t x) {
    return x != 0 && (x & (x - 1)) == 0;
}

int popcount(std::uint64_t x) {
    x = x - ((x >> 1) & 0x5555555555555555ULL);                                 // 2-bit counts
    x = (x & 0x3333333333333333ULL) + ((x >> 2) & 0x3333333333333333ULL);       // 4-bit counts
    x = (x + (x >> 4)) & 0x0F0F0F0F0F0F0F0FULL;                                 // 8-bit counts
    return (int)((x * 0x0101010101010101ULL) >> 56);                            // sum of the 8 bytes
}

std::optional<int> lowest_set_bit(std::uint64_t x) {
    if (x == 0) return std::nullopt;
    x &= 0 - x;                     // only the lowest 1 bit is left
    int i = 0;
    if ((x & 0x00000000FFFFFFFFULL) == 0) i += 32, x >>= 32;
    if ((x & 0x000000000000FFFFULL) == 0) i += 16, x >>= 16;
    if ((x & 0x00000000000000FFULL) == 0) i += 8, x >>= 8;
    if ((x & 0x000000000000000FULL) == 0) i += 4, x >>= 4;
    if ((x & 0x0000000000000003ULL) == 0) i += 2, x >>= 2;
    if ((x & 0x0000000000000001ULL) == 0) i += 1;
    return i;
}

std::optional<std::uint64_t> next_pow2(std::uint64_t x) {
    if (x <= 1) return 1;
    if (x > (1ULL << 63)) return std::nullopt;
    x -= 1;                         // so that a power of two maps to itself
    x |= x >> 1;
    x |= x >> 2;
    x |= x >> 4;
    x |= x >> 8;
    x |= x >> 16;
    x |= x >> 32;                   // every bit below the highest 1 bit is now 1
    return x + 1;
}

std::optional<std::uint64_t> align_up(std::uint64_t x, std::uint64_t a) {
    if (!is_pow2(a)) return std::nullopt;
    std::uint64_t mask = a - 1;
    if (x > UINT64_MAX - mask) {    // x + mask would wrap: the answer is 2^64 unless x is already aligned
        if ((x & mask) == 0) return x;
        return std::nullopt;
    }
    return (x + mask) & ~mask;
}

std::optional<std::size_t> next_set(const std::vector<std::uint64_t>& words, std::size_t from) {
    std::size_t w = from / 64;
    if (w >= words.size()) return std::nullopt;
    std::uint64_t bits = words[w] & (~0ULL << (from % 64));    // drop the bits below `from`
    while (bits == 0) {
        if (++w == words.size()) return std::nullopt;
        bits = words[w];
    }
    return w * 64 + (std::size_t)*lowest_set_bit(bits);
}
