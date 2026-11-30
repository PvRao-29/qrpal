// The glue between tests.py and the learner's code: which names the tests may call, and how each JSON argument
// becomes a C++ value. The learner's file is compiled in under the name solution.cpp.
#include "qrpal.hpp"
#include "solution.cpp"

int main(int argc, char** argv) {
    using qrpal::Args, qrpal::out;
    qrpal::Runner r;
    r.cls<TokenBucket>("TokenBucket",
        [](const Args& a) { return TokenBucket(a.get<long long>(0), a.get<long long>(1)); },
        {
            {"try_consume", [](TokenBucket& b, const Args& a) { return out(b.try_consume(a.get<long long>(0), a.get<long long>(1))); }},
            {"available", [](TokenBucket& b, const Args& a) { return out(b.available(a.get<long long>(0))); }},
            {"wait_ns", [](TokenBucket& b, const Args& a) { return out(b.wait_ns(a.get<long long>(0), a.get<long long>(1))); }},
        });
    return r.run(argc, argv);
}
