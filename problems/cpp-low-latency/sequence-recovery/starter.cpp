#include <stdexcept>
#include <utility>
#include <vector>

// Puts the messages of a sequenced feed back in order, holding at most `window` of them while it waits for a
// missing one, and declaring numbers lost when they fall out of the window.
class SequenceRecovery {
public:
    // first_seq is the first number expected; window >= 1.
    SequenceRecovery(long long first_seq, int window) {
        throw std::logic_error("not implemented");
    }

    // Apply the rules of the statement to one message; return the payloads delivered, in sequence order.
    std::vector<long long> on_message(long long seq, long long payload) {
        throw std::logic_error("not implemented");
    }

    // The lowest sequence number not yet delivered or declared lost.
    long long next_expected() const {
        throw std::logic_error("not implemented");
    }

    // Every number declared lost so far, as maximal {first, last} ranges in increasing order.
    std::vector<std::pair<long long, long long>> lost() const {
        throw std::logic_error("not implemented");
    }

    // Follow-up: declare the numbers below the lowest held one lost, then deliver; {} if nothing is held.
    std::vector<long long> skip_gap() {
        throw std::logic_error("not implemented");
    }

private:
    // your data members
};
