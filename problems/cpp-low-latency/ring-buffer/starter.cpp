#include <cstddef>
#include <optional>
#include <stdexcept>

// A fixed-capacity first-in, first-out queue of long long values, stored in one array that is allocated in the
// constructor and never again.
class RingBuffer {
public:
    explicit RingBuffer(std::size_t capacity) {
        throw std::logic_error("not implemented");
    }

    // Add x as the newest value. Returns false, and changes nothing, if the buffer is full.
    bool push(long long x) {
        throw std::logic_error("not implemented");
    }

    // Remove and return the oldest value, or std::nullopt if the buffer is empty.
    std::optional<long long> pop() {
        throw std::logic_error("not implemented");
    }

    // How many values are stored now.
    std::size_t size() const {
        throw std::logic_error("not implemented");
    }

    // True when size() equals the capacity.
    bool full() const {
        throw std::logic_error("not implemented");
    }

    // Follow-up: add x; if the buffer is full, drop the oldest value to make room.
    void push_overwrite(long long x) {
        throw std::logic_error("not implemented");
    }

    // Follow-up: the i-th oldest value (0 is the one pop() would return), or std::nullopt if i >= size().
    std::optional<long long> at(std::size_t i) const {
        throw std::logic_error("not implemented");
    }

private:
    // your data members
};
