// Flat hash map: open addressing with linear probing, tombstones, and a periodic rebuild.
//
// One array of slots, each holding a key, a value and a state (empty, full or tombstone). A key's home slot is
// hash(key) & (capacity - 1); a lookup walks forward from there, wrapping at the end, until it meets the key or
// an empty slot. Erase leaves a tombstone, so that keys further along the same run stay reachable; insert first
// confirms that the key is absent (walking to an empty slot) and then reuses the first tombstone it passed.
//
// Tombstones never turn back into empty slots by themselves, so under churn the table would fill with them and a
// miss would scan everything. So the map counts them, and when an erase makes them more than a quarter of the
// slots, the live keys are re-inserted into a second array of the same size (allocated in the constructor) and
// the two arrays are swapped. A rebuild costs O(capacity) and comes after at least capacity / 4 erases, so it is
// O(1) amortised per operation. Keys <= capacity / 2 and tombstones <= capacity / 4, so at least a quarter of the
// slots are always empty: every probe loop ends, and a miss stops after a few slots.
//
// The hash is the splitmix64 finaliser: every input bit affects every output bit, so ids that share their low
// bits (multiples of 2^20, a counter shifted left) still spread over the whole table.
//
// Time O(1) expected and amortised per operation at load <= 1/2. Space O(capacity), allocated once.
#include <cstddef>
#include <cstdint>
#include <optional>
#include <vector>

class FlatMap {
public:
    explicit FlatMap(std::size_t capacity) : slots_(capacity), spare_(capacity), mask_(capacity - 1) {}

    bool insert(std::uint64_t key, long long value) {
        std::size_t i = home(key);
        std::size_t grave = NONE;               // first tombstone on the way, if any
        for (;; i = (i + 1) & mask_) {
            Slot& s = slots_[i];
            if (s.state == EMPTY) break;
            if (s.state == FULL && s.key == key) {
                s.value = value;                // existing key: overwrite, even when the map is full
                return true;
            }
            if (s.state == TOMB && grave == NONE) grave = i;
        }
        if (size_ == slots_.size() / 2) return false;   // a new key, and the map is full
        if (grave != NONE) {
            i = grave;                          // reuse the tombstone
            --tombs_;
        }
        slots_[i] = {key, value, FULL};
        ++size_;
        return true;
    }

    std::optional<long long> find(std::uint64_t key) const {
        for (std::size_t i = home(key);; i = (i + 1) & mask_) {
            const Slot& s = slots_[i];
            if (s.state == EMPTY) return std::nullopt;
            if (s.state == FULL && s.key == key) return s.value;
        }
    }

    bool erase(std::uint64_t key) {
        for (std::size_t i = home(key);; i = (i + 1) & mask_) {
            Slot& s = slots_[i];
            if (s.state == EMPTY) return false;
            if (s.state == FULL && s.key == key) {
                s.state = TOMB;                 // keeps the probe chain through this slot intact
                --size_;
                if (++tombs_ * 4 > slots_.size()) rebuild();
                return true;
            }
        }
    }

    std::size_t size() const { return size_; }

private:
    enum State : std::uint8_t { EMPTY, FULL, TOMB };
    struct Slot {
        std::uint64_t key = 0;
        long long value = 0;
        State state = EMPTY;
    };
    static constexpr std::size_t NONE = ~std::size_t(0);

    static std::uint64_t mix(std::uint64_t x) {         // splitmix64 finaliser
        x ^= x >> 30;
        x *= 0xBF58476D1CE4E5B9ULL;
        x ^= x >> 27;
        x *= 0x94D049BB133111EBULL;
        x ^= x >> 31;
        return x;
    }
    std::size_t home(std::uint64_t key) const { return (std::size_t)mix(key) & mask_; }

    // Re-insert the live keys into the spare array (no tombstones there), then swap the arrays. No allocation:
    // vector::swap exchanges two pointers.
    void rebuild() {
        for (Slot& s : spare_) s.state = EMPTY;
        for (const Slot& s : slots_) {
            if (s.state != FULL) continue;
            std::size_t i = home(s.key);
            while (spare_[i].state == FULL) i = (i + 1) & mask_;
            spare_[i] = s;
        }
        slots_.swap(spare_);
        tombs_ = 0;
    }

    std::vector<Slot> slots_;
    std::vector<Slot> spare_;       // same size, used only by rebuild()
    std::size_t mask_;
    std::size_t size_ = 0;          // keys stored
    std::size_t tombs_ = 0;         // tombstones
};
