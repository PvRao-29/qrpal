// The glue between tests.py and the learner's code. A Fill travels as [resting_id, price, qty]; a side as "B" or "S".
#include "qrpal.hpp"
#include "solution.cpp"

template <> struct qrpal::Codec<Fill> {
    static void write(std::string& s, const Fill& f) {
        Codec<std::tuple<long long, long long, long long>>::write(s, {f.resting_id, f.price, f.qty});
    }
};

int main(int argc, char** argv) {
    using qrpal::Args, qrpal::out;
    using E = MatchingEngine;
    qrpal::Runner r;
    r.cls<E>("MatchingEngine",
        [](const Args& a) { return E(a.get<long long>(0), a.get<long long>(1), a.get<std::size_t>(2)); },
        {
            {"limit", [](E& e, const Args& a) { return out(e.limit(a.get<long long>(0), a.get<char>(1), a.get<long long>(2), a.get<long long>(3))); }},
            {"cancel", [](E& e, const Args& a) { return out(e.cancel(a.get<long long>(0))); }},
            {"best_bid", [](E& e, const Args&) { return out(e.best_bid()); }},
            {"best_ask", [](E& e, const Args&) { return out(e.best_ask()); }},
            {"order_qty", [](E& e, const Args& a) { return out(e.order_qty(a.get<long long>(0))); }},
            {"ioc", [](E& e, const Args& a) { return out(e.ioc(a.get<long long>(0), a.get<char>(1), a.get<long long>(2), a.get<long long>(3))); }},
            {"fok", [](E& e, const Args& a) { return out(e.fok(a.get<long long>(0), a.get<char>(1), a.get<long long>(2), a.get<long long>(3))); }},
            {"modify", [](E& e, const Args& a) { return out(e.modify(a.get<long long>(0), a.get<long long>(1), a.get<long long>(2))); }},
        });
    return r.run(argc, argv);
}
