// Token bucket with exact integer arithmetic.
//
// The unit is the nano-token, 10^-9 of a token. A rate of r tokens per second is then exactly r nano-tokens per
// nanosecond, so a refill over dt nanoseconds adds the whole number r * dt: no fraction is ever rounded away. The
// level is kept in nano-tokens, between 0 and capacity * 10^9 <= 10^18, which fits in a long long.
//
// Two products could overflow, and both are avoided before they are formed:
// - r * dt (up to 10^9 * 10^18): first compare dt with the time the bucket needs to fill up,
//   ceil(room / r). If dt is at least that, the bucket is simply full; otherwise r * dt < room <= 10^18.
// - tokens * 10^9 (tokens can be 10^18): a request above the capacity is rejected before the multiplication.
//
// wait_ns: the bucket must gain need = tokens * 10^9 - level nano-tokens at r per ns, so d = ceil(need / r).
// The cap does not get in the way, because tokens <= capacity.
//
// Time O(1) per call. Space O(1).
#include <optional>

class TokenBucket {
public:
    TokenBucket(long long capacity, long long rate_per_sec)
        : capacity_(capacity), rate_(rate_per_sec), full_(capacity * NANO), level_(capacity * NANO) {}

    bool try_consume(long long now_ns, long long tokens) {
        refill(now_ns);
        if (tokens > capacity_) return false;       // also keeps tokens * NANO below 10^18
        long long need = tokens * NANO;
        if (level_ < need) return false;
        level_ -= need;
        return true;
    }

    long long available(long long now_ns) {
        refill(now_ns);
        return level_ / NANO;
    }

    std::optional<long long> wait_ns(long long now_ns, long long tokens) {
        refill(now_ns);
        if (tokens > capacity_) return std::nullopt;
        long long need = tokens * NANO - level_;    // nano-tokens still missing
        if (need <= 0) return 0;
        return (need + rate_ - 1) / rate_;          // round up: the first whole nanosecond with enough
    }

private:
    static constexpr long long NANO = 1'000'000'000;

    void refill(long long now_ns) {
        long long dt = now_ns - last_;
        last_ = now_ns;
        long long room = full_ - level_;
        if (dt >= (room + rate_ - 1) / rate_) level_ = full_;   // dt * rate >= room: full, the rest is lost
        else level_ += rate_ * dt;                              // here rate * dt < room, so no overflow
    }

    long long capacity_;    // tokens
    long long rate_;        // tokens per second = nano-tokens per nanosecond
    long long full_;        // capacity in nano-tokens
    long long level_;       // nano-tokens in the bucket
    long long last_ = 0;    // time of the last refill, ns
};
