---
title: Flat Hash Map for Order Ids
difficulty: Medium
order: 9
minutes: 25
timeout: 10
language: cpp
tags: hashing, cache, memory
---
Every order an exchange acknowledges comes back with an order id, and from then on every execution, cancel and
modify message names the order only by that id. The code that keeps your order state looks the id up millions of
times a second. `std::unordered_map` is the wrong tool for that: it is **node-based** (each insert allocates a
node, each lookup follows a pointer to memory that is probably not in cache), and when it grows it allocates a new
bucket array and rehashes everything, in the middle of whatever burst made it grow.

The standard replacement is a **flat** table with **open addressing**: keys and values live directly in one array
of slots, allocated once. A lookup hashes the key to a slot and, if that slot holds a different key, tries the
next slot, and the next (**linear probing**), until it finds the key or an empty slot. Neighbouring slots share
cache lines, so a typical lookup touches one or two of them.

Implement it for order ids (`std::uint64_t`, from `<cstdint>`) mapping to `long long` values:

```cpp
class FlatMap {
public:
    explicit FlatMap(std::size_t capacity);      // number of slots; a power of two

    bool insert(std::uint64_t key, long long value);    // see the rules below
    std::optional<long long> find(std::uint64_t key) const;   // the value, or std::nullopt if key is absent
    bool erase(std::uint64_t key);               // remove key; false if it was not there
    std::size_t size() const;                    // number of keys stored
};
```

**`insert(key, value)`:**
- if `key` is already stored, overwrite its value and return `true` (`size()` does not change);
- otherwise, if `size() < capacity / 2`, store the new key and return `true`;
- otherwise the map is **full**: return `false` and change nothing. The table never grows: at most half of the
  slots ever hold keys (a load factor of at most 1/2, which keeps probe sequences short).

**Every key is legal, including 0.** So you cannot mark empty slots with a special key; give each slot a small
state field instead (empty, full, or erased).

### The part that needs thought: erase
With linear probing, a key that collided sits *after* the slot it hashed to, and a lookup finds it by walking
forward until it reaches an empty slot. If `erase` simply marks a slot empty, every key further along the same run
of occupied slots becomes unreachable. The classic fix is a **tombstone**: the erased slot is marked "deleted",
which a lookup walks past and an insert may reuse. (Backward-shift deletion, which moves later keys back into the
hole, is also acceptable.)

Tombstones have a cost of their own. Under churn (orders arriving and leaving all day), they pile up until the
table has no empty slots left, and a lookup for an absent key walks the whole array. Your map must stay fast under
churn: clean the tombstones up from time to time (for example, rebuild the table when keys plus tombstones pass
some fraction of the capacity), so that every operation is O(1) amortised.

### Example

```cpp
FlatMap m(8);           // 8 slots: holds at most 4 keys
m.insert(1001, 50);     // true
m.insert(1002, 75);     // true
m.find(1001);           // 50
m.insert(1001, 60);     // true     overwrite; size() is still 2
m.erase(1002);          // true
m.erase(1002);          // false    already gone
m.find(1002);           // std::nullopt
m.insert(0, -5);        // true     0 is an ordinary key
m.insert(7, 1);         // true
m.insert(8, 2);         // true     4 keys: the map is full
m.insert(9, 3);         // false    a new key is refused
m.insert(7, 10);        // true     overwriting an existing key is still allowed
m.size();               // 4
```

### Requirements (the tests check the behaviour; these are on your honour)
- Open addressing with linear probing in arrays you allocate in the constructor. Nothing allocates in `insert`,
  `find` or `erase`.
- No `std::unordered_map`, `std::map` or `std::set`. The tests cannot tell what is inside your class, so this is
  up to you; the Complexity view will show a scan or a tree, and the point is to build the table yourself.
- Hash the key before masking. Order ids are often structured (a counter shifted left, a gateway number in the low
  bits), and `key & (capacity - 1)` sends ids that are multiples of the capacity to the same slot. A
  multiply-and-shift or the splitmix64 finaliser is enough.

### Constraints
- `capacity` is a power of two, \(2 \le \text{capacity} \le 2^{20}\). Keys in the tests are below \(2^{63}\).
- Up to \(5 \times 10^5\) operations in one test. Some tests use keys that are multiples of \(2^{20}\), or
  consecutive ids.
- Standard library only. The tests are built with the standard library's bounds checks switched on, so an
  out-of-range `vector[]` stops the test with an error instead of returning garbage.

### What the interviewer is probing
- Why open addressing beats a node-based map on a hot path: one allocation, contiguous slots, no pointer chasing.
- Do you see why erase cannot just empty the slot, and what tombstones cost over time?
- How do you handle a key that is a legal value of every bit pattern (no sentinel), and a table that is full?
- Hash quality: what happens to linear probing when the keys share their low bits?
