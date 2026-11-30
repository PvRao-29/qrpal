// Prices as integer ticks.
//
// Every decimal string is read as an exact count of nanos (10^-9 units): the digits before the point times 10^9,
// plus the digits after it padded with zeros to 9 places. "101.25" -> 101'250'000'000 and "0.05" -> 50'000'000.
// At most 9 digits on each side, so every count is below 10^18 and fits in a long long.
//
// to_ticks:        price_nanos / tick_nanos when the remainder is 0. (Truncating division is fine here: only
//                  "is the remainder zero" matters, and that does not depend on the rounding direction.)
// notional_nanos:  price_ticks * qty * tick_nanos in __int128. |price_ticks * qty| <= 2^126 fits; if it is
//                  already outside the long long range the whole product is too (tick_nanos >= 1), otherwise
//                  multiplying by tick_nanos < 2^60 still fits in 128 bits. Range-check the result.
// fee_cents:       ceil(|notional| * bps / 10^11): nanos -> currency is / 10^9, bps is / 10^4, currency -> cents
//                  is * 10^2. |notional| <= 2^63 and bps <= 10^4, so the product needs __int128; so does
//                  |LLONG_MIN| itself.
//
// Time O(length of the strings) for to_ticks, O(1) for the rest. No allocation.
#include <climits>
#include <optional>
#include <string>

namespace {

constexpr long long NANOS = 1'000'000'000;

// "-123.456" -> -123'456'000'000. The input matches -?D{1,9}(.D{1,9})?
long long parse_nanos(const std::string& s) {
    std::size_t i = 0;
    bool negative = s[0] == '-';
    if (negative) ++i;
    long long whole = 0;
    for (; i < s.size() && s[i] != '.'; ++i) whole = whole * 10 + (s[i] - '0');
    long long frac = 0;
    int places = 0;
    if (i < s.size())       // skip the point, then read the fraction digits
        for (++i; i < s.size(); ++i, ++places) frac = frac * 10 + (s[i] - '0');
    for (; places < 9; ++places) frac *= 10;
    long long v = whole * NANOS + frac;
    return negative ? -v : v;
}

bool fits(__int128 v) { return v >= LLONG_MIN && v <= LLONG_MAX; }

}  // namespace

std::optional<long long> to_ticks(const std::string& price, const std::string& tick_size) {
    long long p = parse_nanos(price), t = parse_nanos(tick_size);
    if (p % t != 0) return std::nullopt;
    return p / t;
}

std::optional<long long> notional_nanos(long long price_ticks, long long qty, const std::string& tick_size) {
    __int128 v = (__int128)price_ticks * qty;
    if (!fits(v)) return std::nullopt;      // |v * tick| >= |v| because tick is at least 1 nano
    v *= parse_nanos(tick_size);
    if (!fits(v)) return std::nullopt;
    return (long long)v;
}

long long fee_cents(long long notional_nanos, long long bps) {
    constexpr __int128 PER_CENT_BPS = (__int128)NANOS * 10'000 / 100;     // 10^11 nano-bps per cent
    __int128 n = notional_nanos;
    if (n < 0) n = -n;                                                  // safe in 128 bits, even for LLONG_MIN
    return (long long)((n * bps + PER_CENT_BPS - 1) / PER_CENT_BPS);    // round up
}
