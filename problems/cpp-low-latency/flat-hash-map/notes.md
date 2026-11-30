### The idea
Keep every key and value in one array and resolve collisions by walking forward to the next slot. A lookup is a
hash, a mask, and a short scan over neighbouring slots that usually share a cache line: no allocation, no
pointers. Everything else is bookkeeping: a state per slot (because every key is legal), a load limit (so scans
stay short), and a way to erase without cutting probe chains.

### Derivation
**Probing.** `i = hash(key) & (capacity - 1)`, then `i = (i + 1) & (capacity - 1)` until the slot holds `key`
(found) or is empty (absent). Tombstones are walked past. The mask is why the capacity is a power of two.

**Insert** walks to an empty slot first, because only then is the key known to be absent; on the way it remembers
the first tombstone, and reuses it.

**Why tombstones.** Keys `a` and `b` share a home slot; `b` sits one slot after `a`. Empty `a`'s slot on erase and
a lookup of `b` stops there: `b` is lost. A tombstone says "keep walking".

**Cleaning up.** Tombstones only disappear when reused, so under churn they accumulate until a miss scans the
table. The reference counts them; when they pass capacity / 4 it re-inserts the live keys into a spare array
(allocated in the constructor) and swaps the two arrays. That O(capacity) rebuild follows at least capacity / 4
erases: O(1) amortised. Keys ≤ 1/2 and tombstones ≤ 1/4 of the slots, so a quarter are always empty.

**Backward-shift deletion** avoids tombstones: after emptying a slot, walk on and move back any key whose home
is at or before the hole, until an empty slot. More code in erase, no rebuilds, shortest probes.

**Probe lengths.** With random hashing at load \(\alpha\), linear probing needs about
\(\tfrac12\big(1 + \tfrac{1}{1-\alpha}\big)\) probes for a hit and \(\tfrac12\big(1 + \tfrac{1}{(1-\alpha)^2}\big)\)
for a miss: 1.5 and 2.5 at \(\alpha = 1/2\), but 5.5 and 50.5 at \(\alpha = 0.9\). Tombstones count towards
\(\alpha\) for misses.

### Sanity checks
- Capacity 2 holds one key; inserting a second new key returns false, overwriting the first returns true.
- A multiple-of-\(2^{20}\) id stream with `key & mask` puts every key in slot 0: correct, and O(n) per call.
- The Complexity view shows the reference creeping up a few nanoseconds per doubling (the fit may say
  n log n): caches and the TLB, which a random-access structure feels as it grows. The naive versions are O(n)
  per call.

### Usual mistakes
- Key 0 as the "empty" marker: the tests insert 0.
- Allowing more keys than slots minus one: a miss on a table with no empty slot never stops.
- Refusing to overwrite an existing key when the map is full.
- Identity hashing of structured ids; `hash % capacity` (a division) instead of a mask.

### Follow-ups an interviewer asks next
- Faster misses? (Swiss-table style: a byte of metadata per slot with 7 bits of hash, scanned 16 at a time.)
- Why not `std::unordered_map` with `reserve`? (Still one node allocation per insert and a pointer chase per lookup.)
- Grow instead of refusing? (Double into a pre-reserved array, or migrate a few slots per call to bound the pause.)
- An adversary picks your ids? (A seeded hash, so collisions cannot be planned.)
