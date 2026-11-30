// The glue between tests.py and the learner's code: which names the tests may call, and how each JSON argument
// becomes a C++ value. The learner's file is compiled in under the name solution.cpp.
#include "qrpal.hpp"
#include "solution.cpp"

int main(int argc, char** argv) {
    using qrpal::Args, qrpal::out;
    qrpal::Runner r;
    r.cls<FlatMap>("FlatMap",
        [](const Args& a) { return FlatMap(a.get<std::size_t>(0)); },
        {
            {"insert", [](FlatMap& m, const Args& a) { return out(m.insert(a.get<std::uint64_t>(0), a.get<long long>(1))); }},
            {"find", [](FlatMap& m, const Args& a) { return out(m.find(a.get<std::uint64_t>(0))); }},
            {"erase", [](FlatMap& m, const Args& a) { return out(m.erase(a.get<std::uint64_t>(0))); }},
            {"size", [](FlatMap& m, const Args&) { return out(m.size()); }},
        });
    return r.run(argc, argv);
}
