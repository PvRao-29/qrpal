### The idea
Allocate every slot up front and keep the free ones on a stack of indices: acquire pops, release pushes, both
O(1) with no allocator involved. Then stop trusting the references other code holds: a handle carries the
generation it was issued with, every release bumps the slot's generation, and a handle whose generation no
longer matches is refused. A use-after-free becomes a `false` instead of a silent corruption.

### Derivation
Per slot: `gen[i]` (32 bits), `live[i]`, `value[i]`. Plus `free[0..nfree)`, a stack.

| operation | steps |
|---|---|
| `acquire()` | if `nfree == 0`: nullopt. `i = free[--nfree]`, `live[i] = 1`, `value[i] = 0`, return `gen[i] << 32 \| i` |
| `valid(h)` | `i = h & 0xFFFFFFFF`, `g = h >> 32`: `i < capacity && live[i] && gen[i] == g` |
| `release(h)` | if not `valid(h)`: false. `live[i] = 0`, `++gen[i]`, `free[nfree++] = i` |

The constructor fills the stack with `capacity - 1, ..., 0` so that slot 0 is on top.

Why bump on **release**, not on acquire: then a handle stops being valid at the exact moment its owner gives the
slot up, and the next owner gets a new generation. (The two choices give different handle values, which is why
the statement fixes one.)

**The `live` flag can fold into the generation:** odd = in use, even = free, bumped on both acquire and release.
A handle then needs no separate flag check, and \(2^{31}\) reuses per slot before wrap-around.

**Intrusive free list:** a free slot's own storage can hold the index of the next free slot, so the free list
costs no memory at all.

### Sanity checks
- `in_use() + nfree == capacity` after every call.
- A handle is valid from its `acquire` until its `release`, and never again: at most one valid handle per slot.
- A fresh pool hands out handles 0, 1, 2, ...; a reused slot \(i\) comes back as \(k \cdot 2^{32} + i\) after
  \(k\) releases.

### Usual mistakes
- Indexing with the handle's low bits before checking them against the capacity: the checked build stops the
  test; an unchecked build reads someone else's memory.
- Comparing only the index (no generation): stale handles pass.
- A FIFO free list, or scanning for the first free slot: the wrong slot comes back, and the scan is O(capacity).
- Resetting the value on release but not on acquire.

### Follow-ups an interviewer asks next
- Generation wrap-around? (After \(2^{32}\) releases a stale handle matches again; use 64-bit handles with more
  generation bits, or retire a slot whose generation is about to wrap.)
- Objects with constructors? (Raw storage per slot, placement-new on acquire, explicit destructor call on release.)
- Two threads? (A lock-free stack needs an ABA counter next to its top index: the same generation idea.)
- The pool runs out at the open? (Size it from the worst peak seen, with headroom; alert on the high-water mark of
  `in_use()`; reject new orders rather than fall back to `new`.)
