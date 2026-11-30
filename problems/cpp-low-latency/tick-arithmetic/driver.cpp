// The glue between tests.py and the learner's code: which names the tests may call, and how each JSON argument
// becomes a C++ value. The learner's file is compiled in under the name solution.cpp.
#include "qrpal.hpp"
#include "solution.cpp"

int main(int argc, char** argv) {
    using qrpal::Args, qrpal::out;
    qrpal::Runner r;
    r.fn("to_ticks", [](const Args& a) { return out(to_ticks(a.get<std::string>(0), a.get<std::string>(1))); });
    r.fn("notional_nanos", [](const Args& a) {
        return out(notional_nanos(a.get<long long>(0), a.get<long long>(1), a.get<std::string>(2)));
    });
    r.fn("fee_cents", [](const Args& a) { return out(fee_cents(a.get<long long>(0), a.get<long long>(1))); });
    return r.run(argc, argv);
}
