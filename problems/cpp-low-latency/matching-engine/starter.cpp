#include <cstddef>
#include <optional>
#include <stdexcept>
#include <unordered_map>
#include <utility>
#include <vector>

// One trade between the incoming order and a resting one.
struct Fill {
    long long resting_id;   // the order that was resting in the book
    long long price;        // the resting order's price, in ticks
    long long qty;
};

// A price-time-priority limit order book for one instrument. Prices are ticks in [min_price, max_price].
class MatchingEngine {
public:
    // At most max_orders orders rest in the book at any one time: size your storage once, here.
    MatchingEngine(long long min_price, long long max_price, std::size_t max_orders) {
        throw std::logic_error("not implemented");
    }

    // Match against the other side (best price first, oldest first within a price, at the resting price),
    // then rest whatever is left at `price`. side is 'B' (buy) or 'S' (sell). Returns the fills in order.
    std::vector<Fill> limit(long long id, char side, long long price, long long qty) {
        throw std::logic_error("not implemented");
    }

    // Remove a resting order. False if the id is not resting (never seen, filled, or cancelled already).
    bool cancel(long long id) {
        throw std::logic_error("not implemented");
    }

    // [price, total resting quantity at that price] for the best bid / best ask, or std::nullopt if that side
    // is empty.
    std::optional<std::pair<long long, long long>> best_bid() const {
        throw std::logic_error("not implemented");
    }
    std::optional<std::pair<long long, long long>> best_ask() const {
        throw std::logic_error("not implemented");
    }

    // Remaining quantity of a resting order, or std::nullopt if it is not resting.
    std::optional<long long> order_qty(long long id) const {
        throw std::logic_error("not implemented");
    }

    // Follow-up: match like limit(), then drop the remainder instead of resting it.
    std::vector<Fill> ioc(long long id, char side, long long price, long long qty) {
        throw std::logic_error("not implemented");
    }

    // Follow-up: fill all of qty now, or do nothing at all and return no fills.
    std::vector<Fill> fok(long long id, char side, long long price, long long qty) {
        throw std::logic_error("not implemented");
    }

    // Follow-up: change a resting order's price and remaining quantity. std::nullopt if it is not resting.
    // Same price and no more quantity: in place, keeps its queue position, returns no fills. Anything else:
    // cancel and re-enter as limit(id, same side, new_price, new_qty), returning that call's fills.
    std::optional<std::vector<Fill>> modify(long long id, long long new_price, long long new_qty) {
        throw std::logic_error("not implemented");
    }

private:
    // your data members
};
