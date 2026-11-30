// Single-producer, single-consumer lock-free queue.
//
// A ring of `capacity` slots (a power of two) and two counters that only ever grow: tail_ counts pushes and head_
// counts pops. The queue holds tail_ - head_ values, the slot of counter c is c & mask_, and unsigned wrap-around at
// 2^64 is harmless because 2^64 is a multiple of the capacity. Full is tail_ - head_ == capacity, empty is
// head_ == tail_, so all `capacity` slots are usable.
//
// Each counter has exactly one writer: only the producer stores tail_, only the consumer stores head_. That is what
// makes the queue correct without a lock:
//   producer: write the slot, then tail_.store(t + 1, release)    "everything I wrote before this is published"
//   consumer: tail_.load(acquire), then read the slot              "I see everything published before that store"
// and the mirror image for head_: the consumer releases a slot back with head_.store(release) after reading it, and
// the producer's acquire load of head_ guarantees that read is finished before the slot is overwritten. A thread
// loads its own counter with relaxed ordering, because no other thread writes it.
//
// Each side also keeps a private copy of the other side's counter (head_cache_, tail_cache_) and reloads the shared
// one only when the queue looks full (or empty), so in steady state a push or pop touches no cache line that the
// other core is writing. The counters sit on separate 64-byte cache lines (alignas(64)) to avoid false sharing.
//
// Time O(1) per operation, wait-free (no loops, no locks). Space O(capacity), allocated in the constructor.
#include <atomic>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <vector>

class SpscQueue {
public:
    explicit SpscQueue(std::size_t capacity) : mask_(capacity - 1), slots_(capacity) {}

    // Producer thread only.
    bool try_push(long long x) {
        const std::uint64_t t = tail_.load(std::memory_order_relaxed);
        if (t - head_cache_ == slots_.size()) {                   // looks full: has the consumer moved on?
            head_cache_ = head_.load(std::memory_order_acquire);
            if (t - head_cache_ == slots_.size()) return false;
        }
        slots_[t & mask_] = x;
        tail_.store(t + 1, std::memory_order_release);           // publish the slot
        return true;
    }

    // Consumer thread only.
    std::optional<long long> try_pop() {
        const std::uint64_t h = head_.load(std::memory_order_relaxed);
        if (h == tail_cache_) {                                   // looks empty: has the producer published more?
            tail_cache_ = tail_.load(std::memory_order_acquire);
            if (h == tail_cache_) return std::nullopt;
        }
        long long x = slots_[h & mask_];
        head_.store(h + 1, std::memory_order_release);           // hand the slot back
        return x;
    }

    // Exact when no other thread is pushing or popping; a snapshot that may already be stale otherwise.
    std::size_t size() const {
        const std::uint64_t h = head_.load(std::memory_order_acquire);
        const std::uint64_t t = tail_.load(std::memory_order_acquire);    // read after h, so t >= h
        const std::uint64_t n = t - h;
        return n < slots_.size() ? static_cast<std::size_t>(n) : slots_.size();
    }

    bool empty() const { return size() == 0; }

    std::size_t capacity() const { return slots_.size(); }

private:
    // read by both threads, written by neither after construction
    const std::uint64_t mask_;
    std::vector<long long> slots_;

    alignas(64) std::atomic<std::uint64_t> head_{0};    // pops so far: written by the consumer
    std::uint64_t tail_cache_ = 0;                       // the consumer's last view of tail_

    alignas(64) std::atomic<std::uint64_t> tail_{0};    // pushes so far: written by the producer
    std::uint64_t head_cache_ = 0;                       // the producer's last view of head_
};
