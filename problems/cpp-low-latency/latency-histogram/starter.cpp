#include <bit>
#include <cstdint>
#include <optional>
#include <stdexcept>
#include <vector>

// A log-linear histogram of latencies in nanoseconds: a fixed array of counters, allocated in the constructor.
class LatencyHistogram {
public:
    // Keep the top sub_bits significant bits of each value (1 <= sub_bits <= 10).
    explicit LatencyHistogram(int sub_bits) {
        throw std::logic_error("not implemented");
    }

    // Count one value, 0 <= ns <= 2^63 - 1. O(1), no allocation.
    void record(long long ns) {
        throw std::logic_error("not implemented");
    }

    // How many values have been recorded.
    long long count() const {
        throw std::logic_error("not implemented");
    }

    // The largest value recorded (exact), or std::nullopt if none.
    std::optional<long long> max() const {
        throw std::logic_error("not implemented");
    }

    // The largest value of the bucket holding the rank-th smallest value, rank = max(1, ceil(ppm * count / 10^6));
    // std::nullopt if nothing has been recorded.
    std::optional<long long> percentile(long long ppm) const {
        throw std::logic_error("not implemented");
    }

    // Follow-up: the exact mean of the recorded values, or std::nullopt if none.
    std::optional<double> mean() const {
        throw std::logic_error("not implemented");
    }

    // Follow-up: forget everything, without allocating.
    void reset() {
        throw std::logic_error("not implemented");
    }

private:
    // your data members
};
