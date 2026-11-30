// Object pool with a free-list stack and generation-checked handles.
//
// Per slot: its generation, whether it is in use, and its value, each in an array sized in the constructor. The
// free slots sit in a stack of indices (free_[0 .. nfree_ - 1], top at the end). The constructor fills it with
// capacity - 1, ..., 1, 0, so slot 0 is on top and a fresh pool hands out 0, 1, 2, ...
//
// acquire: pop an index, mark the slot in use, clear its value, return (generation << 32) | index.
// release: check the handle; then mark the slot free, bump its generation (so every handle issued for the old
//          owner is now stale) and push the index.
// valid:   index < capacity, slot in use, and the handle's generation equals the slot's.
//
// The index from a handle is checked against the capacity before it is used: the handle comes from outside.
//
// Time O(1) per operation. Space O(capacity), allocated once.
#include <cstddef>
#include <cstdint>
#include <optional>
#include <vector>

class ObjectPool {
public:
    explicit ObjectPool(std::uint32_t capacity)
        : gen_(capacity, 0), live_(capacity, 0), value_(capacity, 0), free_(capacity), nfree_(capacity) {
        for (std::uint32_t k = 0; k < capacity; ++k) free_[k] = capacity - 1 - k;     // slot 0 on top
    }

    std::optional<std::uint64_t> acquire() {
        if (nfree_ == 0) return std::nullopt;
        std::uint32_t i = free_[--nfree_];
        live_[i] = 1;
        value_[i] = 0;
        return handle(i);
    }

    bool release(std::uint64_t h) {
        if (!valid(h)) return false;
        std::uint32_t i = index(h);
        live_[i] = 0;
        ++gen_[i];                  // every handle issued for this use of the slot is now stale
        free_[nfree_++] = i;        // on top: the next acquire reuses it while it is still in cache
        return true;
    }

    bool valid(std::uint64_t h) const {
        std::uint32_t i = index(h);
        return i < gen_.size() && live_[i] && gen_[i] == (std::uint32_t)(h >> 32);   // h >> 32 < 2^32 always
    }

    std::size_t in_use() const { return gen_.size() - nfree_; }

    bool set(std::uint64_t h, long long value) {
        if (!valid(h)) return false;
        value_[index(h)] = value;
        return true;
    }

    std::optional<long long> get(std::uint64_t h) const {
        if (!valid(h)) return std::nullopt;
        return value_[index(h)];
    }

private:
    static std::uint32_t index(std::uint64_t h) { return (std::uint32_t)(h & 0xFFFFFFFFULL); }
    std::uint64_t handle(std::uint32_t i) const { return ((std::uint64_t)gen_[i] << 32) | i; }

    std::vector<std::uint32_t> gen_;    // generation of each slot
    std::vector<std::uint8_t> live_;    // 1 if the slot is in use
    std::vector<long long> value_;      // what the slot holds
    std::vector<std::uint32_t> free_;   // stack of free slot indices
    std::size_t nfree_;                 // its height
};
