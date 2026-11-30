---
title: Gap Recovery on a Sequenced Feed
difficulty: Medium
order: 8
minutes: 25
timeout: 10
language: cpp
tags: market data, fixed capacity, sequencing
---
Exchanges publish market data over UDP multicast. Each packet carries a **sequence number**, one more than the
previous one, and UDP promises nothing: packets can arrive out of order, twice (most feeds are sent on two lines,
A and B, and a handler listens to both), or not at all. The feed handler must hand the book builder every message
**in sequence order**, each exactly once, and as early as possible. When a message is missing it waits a little,
holding the later ones, in the hope that the other line delivers it. It cannot wait forever: past a bounded
window it declares the missing numbers **lost** (and in a real system requests a retransmission or a snapshot)
and moves on.

```cpp
#include <utility>
#include <vector>

class SequenceRecovery {
public:
    SequenceRecovery(long long first_seq, int window);      // the first expected sequence number; window >= 1

    std::vector<long long> on_message(long long seq, long long payload);
        // the payloads delivered because of this message, in sequence order (often none, often one, sometimes many)
    long long next_expected() const;                        // the lowest sequence number not yet delivered or lost
    std::vector<std::pair<long long, long long>> lost() const;
        // every number declared lost so far, as {first, last} ranges (both included), in increasing order
};
```

Write `next` for `next_expected()`. Everything below `next` has been delivered or declared lost. The handler may
**hold** messages with numbers from `next` to `next + window - 1`, the window. `on_message(seq, payload)` does
this, in order:

1. **Ignore** the message, and return an empty list, if `seq < next` (a duplicate or a late arrival of a number
   already delivered or already lost) or if a message with this `seq` is already held (a duplicate: keep the first
   copy).
2. **Hold** it.
3. **Make room.** While `seq >= next + window`, the new message lies outside the window, so the window moves up:
   if `next` is held, deliver it; otherwise declare `next` lost. Then increase `next` by 1.
4. **Deliver** while the message numbered `next` is held: deliver it and increase `next` by 1.
5. Return the payloads delivered in steps 3 and 4, in the order they were delivered.

`lost()` lists **maximal** ranges: two lost numbers in a row are always in the same range. With window 1 the
handler never waits: any jump forward declares the numbers skipped lost at once.

### Example

```cpp
SequenceRecovery r(100, 4);
r.on_message(100, 7);    // {7}          in order: delivered at once, next = 101
r.on_message(102, 9);    // {}           101 is missing: hold 102
r.on_message(103, 4);    // {}           hold 103
r.on_message(101, 8);    // {8, 9, 4}    the gap is filled: 101, 102, 103 go out, next = 104
r.on_message(101, 8);    // {}           a duplicate (the B line): ignored
r.on_message(106, 1);    // {}           104 and 105 missing: hold 106 (the window is 104 to 107)
r.on_message(109, 5);    // {1}          109 does not fit: 104 and 105 are lost, the window becomes 106 to 109,
                         //              106 is delivered, next = 107, and 109 is held
r.next_expected();       // 107
r.on_message(105, 3);    // {}           too late: 105 was declared lost
r.lost();                // {{104, 105}}
```

### Efficiency
- **Fixed memory.** At most `window` messages are ever held. Store them in a ring of `window` slots indexed by
  `seq % window` (allocated in the constructor), not in a growing container.
- **Large jumps.** A handler that reconnects can see a jump of millions of sequence numbers. Step 3 describes
  *what* happens, not how to compute it: moving `next` one number at a time would take millions of iterations.
  Your `on_message` must cost O(1) plus O(`window`) per call in the worst case, whatever the jump, and the losses
  are recorded as ranges, so a jump of \(10^{12}\) is one range.

### Follow-up: give up on the gap now
A real handler does not only wait for the window to fill: a timer fires after a few hundred microseconds and it
gives up on the current gap. Add:

```cpp
    std::vector<long long> skip_gap();
        // if no message is held: do nothing and return {}. Otherwise let h be the lowest held number:
        // declare next .. h - 1 lost, then deliver as in step 4, and return what was delivered
```

Continuing the example, `skip_gap()` declares 107 and 108 lost and delivers 109: it returns `{5}`, and `lost()`
becomes `{{104, 105}, {107, 108}}`.

### Constraints
- \(0 \le\) `first_seq` and every `seq` \(\le 10^{15}\); \(1 \le\) `window` \(\le 10^5\); payloads are any
  `long long`.
- Up to \(2 \times 10^5\) calls per test. Hidden tests replay long reordered, duplicated and lossy streams, and
  jumps of up to \(10^{12}\).
- Standard library only.

### What the interviewer is probing
- Do you get the order of the rules right: duplicates first, then the window, then delivery?
- Can you keep the held messages in fixed memory, and say why `seq % window` never collides?
- Do you see that a big jump must be handled in one step, and that losses belong in ranges?
- What would you do in production with a lost range: request a retransmission, or rebuild from a snapshot?
