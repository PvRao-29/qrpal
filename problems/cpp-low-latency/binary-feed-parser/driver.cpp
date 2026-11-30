// The glue between tests.py and the learner's code. tests.py writes the byte stream as a hex string; the Hex codec
// below decodes it while the arguments are converted, so the benchmark clock times only parse_feed. The result is
// written as {"events": [[timestamp, type, order_id, price, qty], ...], "best_bid": ..., "best_ask": ..., "error": ...}.
#include "qrpal.hpp"
#include "solution.cpp"

namespace feed_driver {
struct Hex {
    std::vector<std::uint8_t> bytes;
};
FeedResult parse_hex(const Hex& h) { return parse_feed(h.bytes); }
}  // namespace feed_driver

template <> struct qrpal::Codec<feed_driver::Hex> {
    static int digit(char c) { return c >= '0' && c <= '9' ? c - '0' : c >= 'a' && c <= 'f' ? c - 'a' + 10 : -1; }
    static feed_driver::Hex read(const Json& j) {
        if (j.kind != Json::Str || j.s.size() % 2) detail::mismatch("a lowercase hex string of even length", j);
        feed_driver::Hex h;
        h.bytes.reserve(j.s.size() / 2);
        for (std::size_t k = 0; k < j.s.size(); k += 2) {
            int hi = digit(j.s[k]), lo = digit(j.s[k + 1]);
            if (hi < 0 || lo < 0) detail::mismatch("a lowercase hex string", j);
            h.bytes.push_back(static_cast<std::uint8_t>(hi << 4 | lo));
        }
        return h;
    }
};

template <> struct qrpal::Codec<Event> {
    static void write(std::string& s, const Event& e) {
        Codec<std::tuple<long long, char, std::uint64_t, long long, long long>>::write(
            s, {e.timestamp, e.type, e.order_id, e.price, e.qty});
    }
};

template <> struct qrpal::Codec<FeedResult> {
    static void write(std::string& s, const FeedResult& r) {
        s += "{\"events\":", Codec<std::vector<Event>>::write(s, r.events);
        s += ",\"best_bid\":", Codec<std::optional<std::pair<long long, long long>>>::write(s, r.best_bid);
        s += ",\"best_ask\":", Codec<std::optional<std::pair<long long, long long>>>::write(s, r.best_ask);
        s += ",\"error\":", Codec<std::optional<std::size_t>>::write(s, r.error);
        s += '}';
    }
};

int main(int argc, char** argv) {
    qrpal::Runner r;
    r.fn("parse_feed", feed_driver::parse_hex);
    return r.run(argc, argv);
}
