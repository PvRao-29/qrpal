#include <cstddef>
#include <cstdint>
#include <cstring>
#include <optional>
#include <stdexcept>
#include <utility>
#include <vector>

// One change to the book, in stream order.
struct Event {
    long long timestamp;        // the message's timestamp (nanoseconds since midnight)
    char type;                  // 'A', 'E', 'X', 'D' (and 'U' in the follow-up)
    std::uint64_t order_id;
    long long price;            // in ticks, sign included
    long long qty;
};

struct FeedResult {
    std::vector<Event> events;                                  // one per message that changed the book
    std::optional<std::pair<long long, long long>> best_bid;    // {price, total quantity at that price}
    std::optional<std::pair<long long, long long>> best_ask;
    std::optional<std::size_t> error;                           // offset of the first bad length prefix
};

// Decode the stream (2-byte big-endian length prefix, then the message), keep the book, report what happened.
FeedResult parse_feed(const std::vector<std::uint8_t>& bytes) {
    throw std::logic_error("not implemented");
}
