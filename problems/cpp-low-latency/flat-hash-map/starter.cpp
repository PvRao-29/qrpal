#include <cstddef>
#include <cstdint>
#include <optional>
#include <stdexcept>
#include <vector>

// A fixed-capacity hash map from order ids to long long values: open addressing with linear probing, in arrays
// allocated in the constructor. Holds at most capacity / 2 keys.
class FlatMap {
public:
    // capacity: the number of slots, a power of two.
    explicit FlatMap(std::size_t capacity) {
        throw std::logic_error("not implemented");
    }

    // Existing key: overwrite the value, return true. New key: store it and return true if size() < capacity / 2,
    // otherwise return false and change nothing.
    bool insert(std::uint64_t key, long long value) {
        throw std::logic_error("not implemented");
    }

    // The value stored for key, or std::nullopt if key is absent.
    std::optional<long long> find(std::uint64_t key) const {
        throw std::logic_error("not implemented");
    }

    // Remove key. Returns false if it was not there.
    bool erase(std::uint64_t key) {
        throw std::logic_error("not implemented");
    }

    // How many keys are stored.
    std::size_t size() const {
        throw std::logic_error("not implemented");
    }

private:
    // your data members
};
