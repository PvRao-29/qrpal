#include <climits>
#include <optional>
#include <stdexcept>
#include <string>

// The price as a whole number of ticks, or std::nullopt if it is not a multiple of the tick size.
// Both are decimal strings such as "101.25" and "0.05". No floating point.
std::optional<long long> to_ticks(const std::string& price, const std::string& tick_size) {
    throw std::logic_error("not implemented");
}

// Follow-up: price_ticks * tick_size * qty in nanos (10^-9 of the currency), or std::nullopt if it does not fit
// in a long long.
std::optional<long long> notional_nanos(long long price_ticks, long long qty, const std::string& tick_size) {
    throw std::logic_error("not implemented");
}

// Follow-up: a fee of bps basis points on |notional_nanos|, in cents, rounded up to the next whole cent.
long long fee_cents(long long notional_nanos, long long bps) {
    throw std::logic_error("not implemented");
}
