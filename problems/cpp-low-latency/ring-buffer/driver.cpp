// The glue between tests.py and the learner's code: which names the tests may call, and how each JSON argument
// becomes a C++ value. The learner's file is compiled in under the name solution.cpp.
#include "qrpal.hpp"
#include "solution.cpp"

int main(int argc, char** argv) {
    using qrpal::Args, qrpal::out, qrpal::none;
    qrpal::Runner r;
    r.cls<RingBuffer>("RingBuffer",
        [](const Args& a) { return RingBuffer(a.get<std::size_t>(0)); },
        {
            {"push", [](RingBuffer& b, const Args& a) { return out(b.push(a.get<long long>(0))); }},
            {"pop", [](RingBuffer& b, const Args&) { return out(b.pop()); }},
            {"size", [](RingBuffer& b, const Args&) { return out(b.size()); }},
            {"full", [](RingBuffer& b, const Args&) { return out(b.full()); }},
            {"push_overwrite", [](RingBuffer& b, const Args& a) { b.push_overwrite(a.get<long long>(0)); return none(); }},
            {"at", [](RingBuffer& b, const Args& a) { return out(b.at(a.get<std::size_t>(0))); }},
        });
    return r.run(argc, argv);
}
