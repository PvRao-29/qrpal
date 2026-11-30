// The glue between tests.py and the learner's code. The test format's integers stop at 2^63 - 1, so tests.py writes
// larger 64-bit unsigned values as decimal strings; u64() below accepts either form.
#include "qrpal.hpp"
#include "solution.cpp"

namespace bits_driver {
std::uint64_t u64(const qrpal::Json& j) {
    std::uint64_t v = 0;
    if (j.kind == qrpal::Json::Int && j.i >= 0) return (std::uint64_t)j.i;
    if (j.kind == qrpal::Json::Str && std::from_chars(j.s.data(), j.s.data() + j.s.size(), v).ptr == j.s.data() + j.s.size())
        return v;
    throw qrpal::Error("expected a 64-bit unsigned integer (an integer, or a decimal string above 2^63 - 1)");
}
std::uint64_t arg(const qrpal::Args& a, std::size_t i) { return u64(a.get<qrpal::Json>(i)); }
}  // namespace bits_driver

int main(int argc, char** argv) {
    using qrpal::Args, qrpal::out, bits_driver::arg;
    qrpal::Runner r;
    r.fn("is_pow2", [](const Args& a) { return out(is_pow2(arg(a, 0))); });
    r.fn("popcount", [](const Args& a) { return out(popcount(arg(a, 0))); });
    r.fn("lowest_set_bit", [](const Args& a) { return out(lowest_set_bit(arg(a, 0))); });
    r.fn("next_pow2", [](const Args& a) { return out(next_pow2(arg(a, 0))); });
    r.fn("align_up", [](const Args& a) { return out(align_up(arg(a, 0), arg(a, 1))); });
    r.fn("next_set", [](const Args& a) {
        std::vector<std::uint64_t> words;
        for (const qrpal::Json& w : a.get<qrpal::Json>(0).a) words.push_back(bits_driver::u64(w));
        return out(next_set(words, a.get<std::size_t>(1)));
    });
    return r.run(argc, argv);
}
