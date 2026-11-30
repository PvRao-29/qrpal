#include <optional>
#include <stdexcept>
#include <utility>
#include <vector>

// A price-level ("L2") book for one instrument whose prices lie in a known band of integer ticks.
class L2Book {
public:
    // Every price passed to the book lies in [min_price, max_price].
    L2Book(long long min_price, long long max_price) {
        throw std::logic_error("not implemented");
    }

    // side 'B' or 'S': set the total quantity at price to qty; qty == 0 removes the level.
    void update(char side, long long price, long long qty) {
        throw std::logic_error("not implemented");
    }

    // The highest bid price with quantity, or std::nullopt if there are no bids.
    std::optional<long long> best_bid() const {
        throw std::logic_error("not implemented");
    }

    // The lowest ask price with quantity, or std::nullopt if there are no asks.
    std::optional<long long> best_ask() const {
        throw std::logic_error("not implemented");
    }

    // best_ask() - best_bid(), or std::nullopt if either side is empty. Can be <= 0 if the book is crossed.
    std::optional<long long> spread() const {
        throw std::logic_error("not implemented");
    }

    // The k-th best non-empty level of a side (k = 0 is the best) as {price, qty}, or std::nullopt.
    std::optional<std::pair<long long, long long>> level(char side, int k) const {
        throw std::logic_error("not implemented");
    }

    // Total quantity on a side at prices within `ticks` of that side's best price (inclusive); 0 if empty.
    long long depth_within(char side, long long ticks) const {
        throw std::logic_error("not implemented");
    }

private:
    // your data members
};
