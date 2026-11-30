// Gap recovery on a sequenced feed.
//
// Held messages always have numbers in [next, next + window), so seq % window is a different slot for each of
// them: a ring of `window` slots, each remembering which sequence number it holds (-1 = empty), is the whole
// buffer. It is allocated in the constructor.
//
// on_message(seq):
//   - seq < next, or slot[seq % window] already holds seq: a duplicate or a late arrival, ignore it.
//   - seq >= next + window: the window must move to start at target = seq - window + 1. Every number from next to
//     target - 1 is delivered if held, lost if not. Held messages can only sit below next + window, so only that
//     stretch is scanned slot by slot; anything beyond it, up to target - 1, is lost as one range. This makes the
//     step O(window) whatever the size of the jump, and it is done BEFORE storing seq, because the message in
//     slot[seq % window] (if any) has a number below target and must be delivered first.
//   - store seq, then deliver while slot[next % window] holds next.
// Lost numbers are appended as ranges, extending the last range when they are consecutive.
//
// Time: O(1) per in-order message, O(window) for a call that moves the window, O(delivered) for the output.
// Space: O(window) for the ring, plus the list of lost ranges.
#include <algorithm>
#include <utility>
#include <vector>

class SequenceRecovery {
public:
    SequenceRecovery(long long first_seq, int window) : next_(first_seq), w_(window), slots_((std::size_t)window) {}

    std::vector<long long> on_message(long long seq, long long payload) {
        std::vector<long long> out;
        if (seq < next_ || slot(seq).seq == seq) return out;       // duplicate or too late
        if (seq >= next_ + w_) {                                   // make room: the window starts at target
            long long target = seq - w_ + 1;
            long long end = std::min(target, next_ + w_);          // nothing is held at or beyond next_ + w_
            for (long long i = next_; i < end; ++i) {
                if (!take(i, out)) lose(i, i);
            }
            if (end < target) lose(end, target - 1);
            next_ = target;
        }
        slot(seq) = {seq, payload};
        ++held_;
        deliver(out);
        return out;
    }

    long long next_expected() const { return next_; }

    std::vector<std::pair<long long, long long>> lost() const { return lost_; }

    std::vector<long long> skip_gap() {
        std::vector<long long> out;
        if (held_ == 0) return out;
        long long h = next_ + 1;
        while (slot(h).seq != h) ++h;                              // the lowest held number, below next_ + w_
        lose(next_, h - 1);
        next_ = h;
        deliver(out);
        return out;
    }

private:
    struct Slot {
        long long seq = -1;     // the sequence number held here, -1 if empty
        long long payload = 0;
    };

    Slot& slot(long long seq) { return slots_[(std::size_t)(seq % w_)]; }

    // deliver message i into out if it is held
    bool take(long long i, std::vector<long long>& out) {
        Slot& s = slot(i);
        if (s.seq != i) return false;
        out.push_back(s.payload);
        s.seq = -1;
        --held_;
        return true;
    }

    void deliver(std::vector<long long>& out) {
        while (take(next_, out)) ++next_;
    }

    void lose(long long first, long long last) {
        if (!lost_.empty() && lost_.back().second == first - 1) lost_.back().second = last;
        else lost_.push_back({first, last});
    }

    long long next_;
    long long w_;
    std::vector<Slot> slots_;
    long long held_ = 0;
    std::vector<std::pair<long long, long long>> lost_;
};
