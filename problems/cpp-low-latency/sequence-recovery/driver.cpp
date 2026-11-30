// The glue between tests.py and the learner's code: which names the tests may call, and how each JSON argument
// becomes a C++ value. The learner's file is compiled in under the name solution.cpp.
#include "qrpal.hpp"
#include "solution.cpp"

int main(int argc, char** argv) {
    using qrpal::Args, qrpal::out;
    qrpal::Runner r;
    r.cls<SequenceRecovery>("SequenceRecovery",
        [](const Args& a) { return SequenceRecovery(a.get<long long>(0), a.get<int>(1)); },
        {
            {"on_message", [](SequenceRecovery& s, const Args& a) {
                return out(s.on_message(a.get<long long>(0), a.get<long long>(1)));
            }},
            {"next_expected", [](SequenceRecovery& s, const Args&) { return out(s.next_expected()); }},
            {"lost", [](SequenceRecovery& s, const Args&) { return out(s.lost()); }},
            {"skip_gap", [](SequenceRecovery& s, const Args&) { return out(s.skip_gap()); }},
        });
    return r.run(argc, argv);
}
