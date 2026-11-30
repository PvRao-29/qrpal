#include <cstddef>
#include <cstdint>
#include <optional>
#include <stdexcept>
#include <vector>

// True if x is a power of two: 1, 2, 4, ..., 2^63. (0 is not.)
bool is_pow2(std::uint64_t x) {
    throw std::logic_error("not implemented");
}

// How many bits of x are 1.
int popcount(std::uint64_t x) {
    throw std::logic_error("not implemented");
}

// Index of the lowest 1 bit of x (0 = least significant), or std::nullopt if x == 0.
std::optional<int> lowest_set_bit(std::uint64_t x) {
    throw std::logic_error("not implemented");
}

// The smallest power of two >= x (next_pow2(0) == 1), or std::nullopt if it does not fit in 64 bits.
std::optional<std::uint64_t> next_pow2(std::uint64_t x) {
    throw std::logic_error("not implemented");
}

// The smallest multiple of a that is >= x, or std::nullopt if a is not a power of two or the answer does not fit.
std::optional<std::uint64_t> align_up(std::uint64_t x, std::uint64_t a) {
    throw std::logic_error("not implemented");
}

// Follow-up: the smallest i >= from such that bit i % 64 of words[i / 64] is 1, or std::nullopt if there is none.
std::optional<std::size_t> next_set(const std::vector<std::uint64_t>& words, std::size_t from) {
    throw std::logic_error("not implemented");
}
