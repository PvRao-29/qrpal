// Binary feed parser.
//
// One pass with a read position `pos`. For each message: check that the 2-byte length prefix fits, read L, check
// that L bytes fit, and only then look inside. A known type whose L is below its fixed size is malformed; extra
// bytes after the known fields are skipped by advancing pos by L, which also skips unknown types whole. Nothing is
// ever read before the check that covers it, so a truncated or lying stream cannot make the parser leave the buffer.
//
// Integers are big-endian on the wire and the machine is little-endian, so every field is assembled byte by byte
// with shifts (be() below). That is portable and defined behaviour; casting the buffer to uint64_t* is not (strict
// aliasing, alignment). The price is read as a uint32 and converted to int32, which keeps the bit pattern, then
// widened to long long, which keeps the sign.
//
// The book: id -> {side, price, remaining} in a hash map, and per side a std::map price -> total remaining
// quantity, so the best bid is the last key of the bid map and the best ask the first key of the ask map.
//
// Time O(B + M log P) for B bytes, M messages and P price levels. Space O(live orders + levels + events).
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <map>
#include <optional>
#include <unordered_map>
#include <utility>
#include <vector>

struct Event {
    long long timestamp;
    char type;
    std::uint64_t order_id;
    long long price;
    long long qty;
};

struct FeedResult {
    std::vector<Event> events;
    std::optional<std::pair<long long, long long>> best_bid;
    std::optional<std::pair<long long, long long>> best_ask;
    std::optional<std::size_t> error;
};

namespace feed {

// The n-byte big-endian unsigned integer at p (n <= 8). The caller has checked that the n bytes exist.
inline std::uint64_t be(const std::uint8_t* p, int n) {
    std::uint64_t v = 0;
    for (int k = 0; k < n; ++k) v = v << 8 | p[k];
    return v;
}

inline long long price_at(const std::uint8_t* p) {
    return static_cast<std::int32_t>(static_cast<std::uint32_t>(be(p, 4)));    // two's complement, sign kept
}

// Fixed size of a known message type (type byte included), 0 for a type this parser does not know.
inline std::size_t size_of(char type) {
    switch (type) {
    case 'A': return 24;
    case 'E': return 19;
    case 'X': return 19;
    case 'D': return 15;
    case 'U': return 31;
    default: return 0;
    }
}

struct Order {
    char side;
    long long price;
    long long qty;
};

class Book {
public:
    void add(std::uint64_t id, char side, long long price, long long qty) {
        orders_[id] = {side, price, qty};
        levels(side)[price] += qty;
    }

    const Order* find(std::uint64_t id) const {
        auto it = orders_.find(id);
        return it == orders_.end() ? nullptr : &it->second;
    }

    // Take qty off a live order; remove it when nothing is left.
    void reduce(std::uint64_t id, long long qty) {
        auto it = orders_.find(id);
        auto& lv = levels(it->second.side);
        auto level = lv.find(it->second.price);
        if ((level->second -= qty) == 0) lv.erase(level);
        if ((it->second.qty -= qty) == 0) orders_.erase(it);
    }

    std::optional<std::pair<long long, long long>> best(char side) const {
        const auto& lv = side == 'B' ? bids_ : asks_;
        if (lv.empty()) return std::nullopt;
        auto it = side == 'B' ? std::prev(lv.end()) : lv.begin();
        return std::pair{it->first, it->second};
    }

private:
    std::map<long long, long long>& levels(char side) { return side == 'B' ? bids_ : asks_; }

    std::unordered_map<std::uint64_t, Order> orders_;
    std::map<long long, long long> bids_, asks_;
};

}  // namespace feed

FeedResult parse_feed(const std::vector<std::uint8_t>& bytes) {
    using feed::be;
    FeedResult r;
    feed::Book book;
    const std::uint8_t* data = bytes.data();
    const std::size_t n = bytes.size();
    r.events.reserve(n / 15);                   // at most one event per 15 bytes: no regrowth while parsing
    std::size_t pos = 0;
    while (pos < n) {
        if (n - pos < 2) {                      // not even room for the length prefix
            r.error = pos;
            break;
        }
        std::size_t len = be(data + pos, 2);
        if (len == 0 || len > n - pos - 2) {    // empty, or runs past the end of the stream
            r.error = pos;
            break;
        }
        const std::uint8_t* m = data + pos + 2;
        char type = static_cast<char>(m[0]);
        std::size_t need = feed::size_of(type);
        if (len < need) {                       // a known type, cut short
            r.error = pos;
            break;
        }
        long long ts = need ? static_cast<long long>(be(m + 1, 6)) : 0;
        switch (type) {
        case 'A': {
            std::uint64_t id = be(m + 7, 8);
            char side = static_cast<char>(m[15]);
            long long qty = static_cast<long long>(be(m + 16, 4));
            long long price = feed::price_at(m + 20);
            book.add(id, side, price, qty);
            r.events.push_back({ts, 'A', id, price, qty});
            break;
        }
        case 'E':
        case 'X': {
            std::uint64_t id = be(m + 7, 8);
            long long qty = static_cast<long long>(be(m + 15, 4));
            if (const feed::Order* o = book.find(id)) {
                long long price = o->price;
                book.reduce(id, qty);
                r.events.push_back({ts, type, id, price, qty});
            }
            break;
        }
        case 'D': {
            std::uint64_t id = be(m + 7, 8);
            if (const feed::Order* o = book.find(id)) {
                long long price = o->price, left = o->qty;
                book.reduce(id, left);
                r.events.push_back({ts, 'D', id, price, left});
            }
            break;
        }
        case 'U': {
            std::uint64_t old_id = be(m + 7, 8), new_id = be(m + 15, 8);
            long long qty = static_cast<long long>(be(m + 23, 4));
            long long price = feed::price_at(m + 27);
            if (const feed::Order* o = book.find(old_id)) {
                char side = o->side;
                book.reduce(old_id, o->qty);
                book.add(new_id, side, price, qty);
                r.events.push_back({ts, 'U', new_id, price, qty});
            }
            break;
        }
        default:                                // unknown type: skipped whole
            break;
        }
        pos += 2 + len;                         // also skips any bytes beyond the known fields
    }
    r.best_bid = book.best('B');
    r.best_ask = book.best('S');
    return r;
}
