#include <atomic>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <stdexcept>
#include <vector>

// A fixed-capacity queue of long long values between exactly two threads: one thread only ever calls try_push,
// another only ever calls try_pop. No locks: std::atomic indices with acquire/release ordering.
// (The tests also call stress(n_items, capacity), which is in the test driver: it runs a real producer thread and
// a real consumer thread through your queue.)
class SpscQueue {
public:
    // capacity is a power of two; the queue holds up to `capacity` values.
    explicit SpscQueue(std::size_t capacity) {
        throw std::logic_error("not implemented");
    }

    // Producer thread only. Add x as the newest value; false, and no change, if the queue is full.
    bool try_push(long long x) {
        throw std::logic_error("not implemented");
    }

    // Consumer thread only. Remove and return the oldest value, or std::nullopt if the queue is empty.
    std::optional<long long> try_pop() {
        throw std::logic_error("not implemented");
    }

    // How many values are stored (exact when the other thread is idle).
    std::size_t size() const {
        throw std::logic_error("not implemented");
    }

    // size() == 0.
    bool empty() const {
        throw std::logic_error("not implemented");
    }

    // The capacity given to the constructor.
    std::size_t capacity() const {
        throw std::logic_error("not implemented");
    }

private:
    // your data members
};
