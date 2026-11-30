// Ring buffer.
//
// One array of `capacity` slots, allocated once. Two numbers describe the queue: head_ is the slot of the oldest
// value and count_ is how many values are stored. The values occupy slots head_, head_ + 1, ..., head_ + count_ - 1,
// each taken mod capacity, so the next free slot is (head_ + count_) mod capacity.
//
// Storing a count instead of a tail index removes the classic ambiguity: with head and tail alone, head == tail
// describes both an empty buffer and a full one.
//
// head_ < capacity and count_ <= capacity, so every index computed here is below 2 * capacity and "mod capacity"
// is one compare and one subtract. No division on the hot path, and no restriction on the capacity.
//
// Time O(1) per operation. Space O(capacity), allocated in the constructor and never again.
#include <cstddef>
#include <optional>
#include <vector>

class RingBuffer {
public:
    explicit RingBuffer(std::size_t capacity) : slots_(capacity) {}

    bool push(long long x) {
        if (full()) return false;
        slots_[wrap(head_ + count_)] = x;
        ++count_;
        return true;
    }

    std::optional<long long> pop() {
        if (count_ == 0) return std::nullopt;
        long long x = slots_[head_];
        head_ = wrap(head_ + 1);
        --count_;
        return x;
    }

    std::size_t size() const { return count_; }

    bool full() const { return count_ == slots_.size(); }

    void push_overwrite(long long x) {
        if (!full()) {
            push(x);
            return;
        }
        slots_[head_] = x;          // the oldest value's slot is exactly where the newest belongs
        head_ = wrap(head_ + 1);    // the second-oldest is now the oldest; count_ stays at capacity
    }

    std::optional<long long> at(std::size_t i) const {
        if (i >= count_) return std::nullopt;
        return slots_[wrap(head_ + i)];
    }

private:
    // i mod capacity, for any i < 2 * capacity
    std::size_t wrap(std::size_t i) const { return i >= slots_.size() ? i - slots_.size() : i; }

    std::vector<long long> slots_;
    std::size_t head_ = 0;      // slot of the oldest value
    std::size_t count_ = 0;     // number of values stored
};
