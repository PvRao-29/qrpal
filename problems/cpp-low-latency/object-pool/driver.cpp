// The glue between tests.py and the learner's code: which names the tests may call, and how each JSON argument
// becomes a C++ value. The learner's file is compiled in under the name solution.cpp.
#include "qrpal.hpp"
#include "solution.cpp"

int main(int argc, char** argv) {
    using qrpal::Args, qrpal::out;
    qrpal::Runner r;
    r.cls<ObjectPool>("ObjectPool",
        [](const Args& a) { return ObjectPool(a.get<std::uint32_t>(0)); },
        {
            {"acquire", [](ObjectPool& p, const Args&) { return out(p.acquire()); }},
            {"release", [](ObjectPool& p, const Args& a) { return out(p.release(a.get<std::uint64_t>(0))); }},
            {"valid", [](ObjectPool& p, const Args& a) { return out(p.valid(a.get<std::uint64_t>(0))); }},
            {"in_use", [](ObjectPool& p, const Args&) { return out(p.in_use()); }},
            {"set", [](ObjectPool& p, const Args& a) { return out(p.set(a.get<std::uint64_t>(0), a.get<long long>(1))); }},
            {"get", [](ObjectPool& p, const Args& a) { return out(p.get(a.get<std::uint64_t>(0))); }},
        });
    return r.run(argc, argv);
}
