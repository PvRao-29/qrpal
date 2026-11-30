#include <cstddef>
#include <cstdint>
#include <optional>
#include <stdexcept>
#include <vector>

// A fixed pool of slots with a last-in, first-out free list. A handle is (generation << 32) | index; a slot's
// generation starts at 0 and goes up by one each time the slot is released.
class ObjectPool {
public:
    // Slots 0 .. capacity - 1, all free. A fresh pool hands out slot 0 first, then 1, 2, ...
    explicit ObjectPool(std::uint32_t capacity) {
        throw std::logic_error("not implemented");
    }

    // Take the free slot on top of the free list and return its handle, or std::nullopt if none is free.
    std::optional<std::uint64_t> acquire() {
        throw std::logic_error("not implemented");
    }

    // If the handle is valid, free its slot (it goes on top of the free list) and return true; otherwise false.
    bool release(std::uint64_t handle) {
        throw std::logic_error("not implemented");
    }

    // True if the handle's index is below the capacity, that slot is in use, and the generations match.
    bool valid(std::uint64_t handle) const {
        throw std::logic_error("not implemented");
    }

    // How many slots are in use.
    std::size_t in_use() const {
        throw std::logic_error("not implemented");
    }

    // Follow-up: store value in the handle's slot. False, and no change, if the handle is invalid.
    bool set(std::uint64_t handle, long long value) {
        throw std::logic_error("not implemented");
    }

    // Follow-up: the value in the handle's slot (0 right after acquire), or std::nullopt if the handle is invalid.
    std::optional<long long> get(std::uint64_t handle) const {
        throw std::logic_error("not implemented");
    }

private:
    // your data members
};
