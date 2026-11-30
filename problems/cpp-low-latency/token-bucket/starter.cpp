#include <optional>
#include <stdexcept>

// A token bucket on nanosecond timestamps: holds up to `capacity` tokens, refills continuously at `rate_per_sec`
// tokens per second, starts full at time 0. Integer arithmetic only.
class TokenBucket {
public:
    TokenBucket(long long capacity, long long rate_per_sec) {
        throw std::logic_error("not implemented");
    }

    // Refill up to now_ns. Then, if the bucket holds at least `tokens`, remove them and return true; otherwise
    // return false (the refill still happened).
    bool try_consume(long long now_ns, long long tokens) {
        throw std::logic_error("not implemented");
    }

    // Follow-up: refill up to now_ns, then return the number of whole tokens in the bucket.
    long long available(long long now_ns) {
        throw std::logic_error("not implemented");
    }

    // Follow-up: refill up to now_ns, then return the smallest d >= 0 such that try_consume(now_ns + d, tokens)
    // would succeed if nothing else happened first, or std::nullopt if tokens > capacity.
    std::optional<long long> wait_ns(long long now_ns, long long tokens) {
        throw std::logic_error("not implemented");
    }

private:
    // your data members
};
