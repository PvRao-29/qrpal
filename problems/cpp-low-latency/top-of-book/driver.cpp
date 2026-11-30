// The glue between tests.py and the learner's code: which names the tests may call, and how each JSON argument
// becomes a C++ value. A side is a one-character string in tests.py ("B" or "S") and a char here.
#include "qrpal.hpp"
#include "solution.cpp"

int main(int argc, char** argv) {
    using qrpal::Args, qrpal::out, qrpal::none;
    qrpal::Runner r;
    r.cls<L2Book>("L2Book",
        [](const Args& a) { return L2Book(a.get<long long>(0), a.get<long long>(1)); },
        {
            {"update", [](L2Book& b, const Args& a) {
                b.update(a.get<char>(0), a.get<long long>(1), a.get<long long>(2));
                return none();
            }},
            {"best_bid", [](L2Book& b, const Args&) { return out(b.best_bid()); }},
            {"best_ask", [](L2Book& b, const Args&) { return out(b.best_ask()); }},
            {"spread", [](L2Book& b, const Args&) { return out(b.spread()); }},
            {"level", [](L2Book& b, const Args& a) { return out(b.level(a.get<char>(0), a.get<int>(1))); }},
            {"depth_within", [](L2Book& b, const Args& a) { return out(b.depth_within(a.get<char>(0), a.get<long long>(1))); }},
        });
    return r.run(argc, argv);
}
