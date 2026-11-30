// The glue between tests.py and the learner's code: which names the tests may call, and how each JSON argument
// becomes a C++ value. The learner's file is compiled in under the name solution.cpp.
#include "qrpal.hpp"
#include "solution.cpp"

int main(int argc, char** argv) {
    using qrpal::Args, qrpal::out, qrpal::none;
    qrpal::Runner r;
    r.cls<LatencyHistogram>("LatencyHistogram",
        [](const Args& a) { return LatencyHistogram(a.get<int>(0)); },
        {
            {"record", [](LatencyHistogram& h, const Args& a) { h.record(a.get<long long>(0)); return none(); }},
            {"count", [](LatencyHistogram& h, const Args&) { return out(h.count()); }},
            {"max", [](LatencyHistogram& h, const Args&) { return out(h.max()); }},
            {"percentile", [](LatencyHistogram& h, const Args& a) { return out(h.percentile(a.get<long long>(0))); }},
            {"mean", [](LatencyHistogram& h, const Args&) { return out(h.mean()); }},
            {"reset", [](LatencyHistogram& h, const Args&) { h.reset(); return none(); }},
        });
    return r.run(argc, argv);
}
