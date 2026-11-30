// Price-time-priority matching engine on a bounded tick band.
//
// Layout. Each side has one Level per tick of the band, in a vector indexed by price - min_price: the head and
// tail of that price's queue and the total resting quantity there. Orders live in one node pool (a vector of
// Node, sized once in the constructor); each node holds its id, remaining quantity, price index, side, and the
// pool indices of its neighbours in the level's queue. That queue is an intrusive doubly linked list: the links
// sit inside the nodes, so joining or leaving a queue allocates nothing and removing from the middle is O(1).
// Freed nodes go on a free list and are reused. An id -> node index hash map finds an order for cancel / modify.
//
// Best prices. best_bid_ is the highest bid index with a non-empty level (-1 if none) and best_ask_ the lowest
// ask index (the band size if none). Resting an order can only improve the best: one compare. When the best
// level empties, walk away from the spread to the next non-empty level. That walk is the only non-constant
// step; with activity near the touch the levels there are dense and it is a step or two.
//
// Matching. While the incoming order has quantity left and the opposite best crosses its limit, trade with the
// head of the best level, at that level's price, for the smaller remaining quantity. A partly filled resting
// order stays at the head; a filled one is unlinked.
//
// Time per operation: O(1) for cancel, a quantity-reducing modify, order_qty and the best queries; O(1 + fills
// + levels emptied + empty ticks skipped) for limit / ioc / fok (fok also sums the crossing levels first).
// Space O(band + max_orders), allocated in the constructor. (std::unordered_map still allocates one node per
// insert; a flat open-addressing table removes that last allocation.)
#include <algorithm>
#include <cstddef>
#include <optional>
#include <unordered_map>
#include <utility>
#include <vector>

struct Fill {
    long long resting_id;   // the order that was resting in the book
    long long price;        // the resting order's price
    long long qty;
};

class MatchingEngine {
public:
    MatchingEngine(long long min_price, long long max_price, std::size_t max_orders)
        : min_(min_price), n_(max_price - min_price + 1), bids_(n_), asks_(n_), best_ask_(n_) {
        nodes_.reserve(max_orders);
        free_.reserve(max_orders);
        where_.reserve(max_orders);
    }

    std::vector<Fill> limit(long long id, char side, long long price, long long qty) {
        std::vector<Fill> fills;
        long long left = match(side == 'B', price - min_, qty, fills);
        if (left > 0) rest(id, side == 'B', price - min_, left);
        return fills;
    }

    std::vector<Fill> ioc(long long id, char side, long long price, long long qty) {
        std::vector<Fill> fills;
        match(side == 'B', price - min_, qty, fills);   // whatever is left is dropped
        return fills;
    }

    std::vector<Fill> fok(long long id, char side, long long price, long long qty) {
        std::vector<Fill> fills;
        if (crossing_qty(side == 'B', price - min_, qty) >= qty) match(side == 'B', price - min_, qty, fills);
        return fills;
    }

    bool cancel(long long id) {
        auto it = where_.find(id);
        if (it == where_.end()) return false;
        remove(it->second);
        return true;
    }

    std::optional<std::vector<Fill>> modify(long long id, long long new_price, long long new_qty) {
        auto it = where_.find(id);
        if (it == where_.end()) return std::nullopt;
        Node& o = nodes_[it->second];
        long long idx = new_price - min_;
        if (idx == o.level && new_qty <= o.qty) {           // a reduction in place keeps the queue position
            side(o.bid)[o.level].total -= o.qty - new_qty;
            o.qty = new_qty;
            return std::vector<Fill>{};
        }
        char s = o.bid ? 'B' : 'S';
        remove(it->second);                                 // anything else is a cancel and a new order
        return limit(id, s, new_price, new_qty);
    }

    std::optional<std::pair<long long, long long>> best_bid() const {
        if (best_bid_ < 0) return std::nullopt;
        return std::pair{min_ + best_bid_, bids_[best_bid_].total};
    }

    std::optional<std::pair<long long, long long>> best_ask() const {
        if (best_ask_ >= n_) return std::nullopt;
        return std::pair{min_ + best_ask_, asks_[best_ask_].total};
    }

    std::optional<long long> order_qty(long long id) const {
        auto it = where_.find(id);
        if (it == where_.end()) return std::nullopt;
        return nodes_[it->second].qty;
    }

private:
    struct Level {
        int head = -1, tail = -1;   // pool indices of the oldest and newest order, -1 if the level is empty
        long long total = 0;        // resting quantity at this price
    };
    struct Node {
        long long id = 0, qty = 0;
        long long level = 0;        // price - min_price
        int prev = -1, next = -1;   // neighbours in the level's queue
        bool bid = false;
    };

    std::vector<Level>& side(bool bid) { return bid ? bids_ : asks_; }

    // Trade an incoming order (bid side or not, limit index p) against the other side. Returns what is left.
    long long match(bool bid, long long p, long long left, std::vector<Fill>& fills) {
        std::vector<Level>& other = side(!bid);
        long long& best = bid ? best_ask_ : best_bid_;
        while (left > 0 && (bid ? best < n_ && best <= p : best >= 0 && best >= p)) {
            Level& level = other[best];
            int k = level.head;
            Node& o = nodes_[k];
            long long q = std::min(left, o.qty);
            fills.push_back({o.id, min_ + best, q});
            left -= q;
            o.qty -= q;
            level.total -= q;
            if (o.qty == 0) remove(k);      // moves `best` on if the level is now empty
        }
        return left;
    }

    // Opposite-side quantity at prices that cross limit index p, counted until it reaches `need`.
    long long crossing_qty(bool bid, long long p, long long need) const {
        long long sum = 0;
        if (bid)
            for (long long i = best_ask_; i < n_ && i <= p && sum < need; ++i) sum += asks_[i].total;
        else
            for (long long i = best_bid_; i >= 0 && i >= p && sum < need; --i) sum += bids_[i].total;
        return sum;
    }

    void rest(long long id, bool bid, long long idx, long long qty) {
        int k;
        if (!free_.empty()) {
            k = free_.back();
            free_.pop_back();
        } else {
            k = (int)nodes_.size();
            nodes_.emplace_back();
        }
        Level& level = side(bid)[idx];
        nodes_[k] = Node{id, qty, idx, level.tail, -1, bid};
        if (level.tail >= 0) nodes_[level.tail].next = k;
        else level.head = k;
        level.tail = k;
        level.total += qty;
        where_[id] = k;
        if (bid) best_bid_ = std::max(best_bid_, idx);
        else best_ask_ = std::min(best_ask_, idx);
    }

    // Unlink node k from its queue, free it, and move the best price on if its level was the best and emptied.
    void remove(int k) {
        Node& o = nodes_[k];
        Level& level = side(o.bid)[o.level];
        level.total -= o.qty;
        if (o.prev >= 0) nodes_[o.prev].next = o.next;
        else level.head = o.next;
        if (o.next >= 0) nodes_[o.next].prev = o.prev;
        else level.tail = o.prev;
        if (level.head < 0) {
            if (o.bid && o.level == best_bid_)
                while (best_bid_ >= 0 && bids_[best_bid_].head < 0) --best_bid_;
            if (!o.bid && o.level == best_ask_)
                while (best_ask_ < n_ && asks_[best_ask_].head < 0) ++best_ask_;
        }
        where_.erase(o.id);
        free_.push_back(k);
    }

    long long min_;                 // price of index 0
    long long n_;                   // number of ticks in the band
    std::vector<Level> bids_, asks_;
    long long best_bid_ = -1;       // highest non-empty bid index, -1 if none
    long long best_ask_;            // lowest non-empty ask index, n_ if none
    std::vector<Node> nodes_;       // the order pool
    std::vector<int> free_;         // pool slots to reuse
    std::unordered_map<long long, int> where_;   // resting order id -> pool index
};
