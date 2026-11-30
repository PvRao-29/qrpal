// Top of book from price-level updates.
//
// One array of quantities per side, indexed by price - min_price, allocated once. Each side also remembers the
// index of its best non-empty level (-1 when the side is empty):
//   - a quantity at a better price than the best makes it the best;
//   - removing the best level scans away from the touch to the next non-empty index (the bids scan down, the asks
//     scan up), which is O(1) when the book is dense near the top, as it is in practice;
//   - level(k) and depth_within(ticks) walk from the best index, skipping empty prices.
// Both sides use one Side struct with a direction: +1 means "better is higher" (bids), -1 "better is lower" (asks).
//
// Time: update and the best/spread queries O(1) amortised for flow near the top, O(band) in the worst case when
// the best level is removed and the next one is far away. level(k) and depth_within(t) are O(prices covered).
// Space: O(max_price - min_price), allocated in the constructor.
#include <optional>
#include <utility>
#include <vector>

class L2Book {
public:
    L2Book(long long min_price, long long max_price)
        : min_(min_price), bids_(max_price - min_price + 1, +1), asks_(max_price - min_price + 1, -1) {}

    void update(char side, long long price, long long qty) {
        Side& s = side == 'B' ? bids_ : asks_;
        long long i = price - min_;
        s.qty[i] = qty;
        if (qty > 0) {
            if (s.best < 0 || s.better(i, s.best)) s.best = i;
        } else if (i == s.best) {
            s.best = s.next_from(i - s.dir);    // the best level is gone: look further from the touch
        }
    }

    std::optional<long long> best_bid() const { return price_of(bids_.best); }
    std::optional<long long> best_ask() const { return price_of(asks_.best); }

    std::optional<long long> spread() const {
        if (bids_.best < 0 || asks_.best < 0) return std::nullopt;
        return asks_.best - bids_.best;
    }

    std::optional<std::pair<long long, long long>> level(char side, int k) const {
        const Side& s = side == 'B' ? bids_ : asks_;
        for (long long i = s.best; i >= 0; i = s.next_from(i - s.dir))
            if (k-- == 0) return std::pair{min_ + i, s.qty[i]};
        return std::nullopt;
    }

    long long depth_within(char side, long long ticks) const {
        const Side& s = side == 'B' ? bids_ : asks_;
        if (s.best < 0) return 0;
        long long total = 0;
        for (long long d = 0; d <= ticks; ++d) {
            long long i = s.best - s.dir * d;
            if (i < 0 || i >= (long long)s.qty.size()) break;
            total += s.qty[i];
        }
        return total;
    }

private:
    struct Side {
        Side(long long n, int direction) : qty(n, 0), dir(direction) {}

        bool better(long long i, long long j) const { return dir > 0 ? i > j : i < j; }

        // the first non-empty index at i or further from the touch; -1 if there is none
        long long next_from(long long i) const {
            for (; i >= 0 && i < (long long)qty.size(); i -= dir)
                if (qty[i] > 0) return i;
            return -1;
        }

        std::vector<long long> qty;     // quantity at each price, 0 = no level
        long long best = -1;            // index of the best non-empty level, -1 if the side is empty
        int dir;                        // +1: higher is better (bids); -1: lower is better (asks)
    };

    std::optional<long long> price_of(long long i) const {
        if (i < 0) return std::nullopt;
        return min_ + i;
    }

    long long min_;
    Side bids_, asks_;
};
