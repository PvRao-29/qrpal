// Log-linear latency histogram.
//
// A value v of bit width w <= s gets bucket v. Above that, the bucket keeps the top s bits: with shift = w - s,
// top = v >> shift lies in [2^(s-1), 2^s), and the buckets of one bit width are numbered by top - 2^(s-1).
// Laying the widths out one after another:
//
//     index(v) = v                                                    if w <= s
//              = 2^s + (shift - 1) * 2^(s-1) + (top - 2^(s-1))        otherwise
//
// Values go up to 2^63 - 1 (w <= 63), so there are 2^s + (63 - s) * 2^(s-1) buckets: 3,712 for s = 7. The largest
// value of a bucket is ((top + 1) << shift) - 1, computed in unsigned arithmetic because it reaches 2^63 - 1.
//
// record: O(1), one bit_width and one increment. percentile: O(number of buckets), a running sum up to the rank.
// Memory: the counters, allocated in the constructor; reset() zeroes them in place.
#include <algorithm>
#include <bit>
#include <cstdint>
#include <optional>
#include <vector>

class LatencyHistogram {
public:
    explicit LatencyHistogram(int sub_bits)
        : s_(sub_bits), counts_((std::size_t{1} << s_) + (std::size_t)(63 - s_) * (std::size_t{1} << (s_ - 1)), 0) {}

    void record(long long ns) {
        ++counts_[index((std::uint64_t)ns)];
        ++n_;
        sum_ += ns;
        max_ = std::max(max_, ns);
    }

    long long count() const { return n_; }

    std::optional<long long> max() const {
        if (n_ == 0) return std::nullopt;
        return max_;
    }

    std::optional<long long> percentile(long long ppm) const {
        if (n_ == 0) return std::nullopt;
        long long rank = std::max(1LL, (ppm * n_ + 999'999) / 1'000'000);      // ceil, in integers
        long long seen = 0;
        for (std::size_t i = 0; i < counts_.size(); ++i) {
            seen += counts_[i];
            if (seen >= rank) return (long long)upper(i);
        }
        return std::nullopt;    // unreachable: the counts add up to n_ >= rank
    }

    std::optional<double> mean() const {
        if (n_ == 0) return std::nullopt;
        return (double)sum_ / (double)n_;
    }

    void reset() {
        std::fill(counts_.begin(), counts_.end(), 0);
        n_ = sum_ = max_ = 0;
    }

private:
    std::size_t index(std::uint64_t v) const {
        int w = std::bit_width(v);
        if (w <= s_) return (std::size_t)v;
        int shift = w - s_;
        std::uint64_t top = v >> shift;
        return (std::size_t{1} << s_) + (std::size_t)(shift - 1) * (std::size_t{1} << (s_ - 1)) +
               (std::size_t)(top - (std::uint64_t{1} << (s_ - 1)));
    }

    // the largest value whose index is i: the inverse of index()
    std::uint64_t upper(std::size_t i) const {
        std::size_t exact = std::size_t{1} << s_, per_width = std::size_t{1} << (s_ - 1);
        if (i < exact) return i;
        int shift = (int)((i - exact) / per_width) + 1;
        std::uint64_t top = per_width + (i - exact) % per_width;
        return ((top + 1) << shift) - 1;
    }

    int s_;
    std::vector<long long> counts_;
    long long n_ = 0, sum_ = 0, max_ = 0;
};
