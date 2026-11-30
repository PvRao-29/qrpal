### The idea
Both lists are sorted by time. As you walk through the trades in order, the prevailing quote can only stay where
it is or move forward. So one pointer into the quotes, advanced as needed and never rewound, serves every trade.
This is the **two-pointer** pattern: two sorted sequences, two indices, each moving only forward.

### Derivation
Keep `j`, the index of the latest quote known to be at or before the current trade (`j = -1` means none). For each
trade time \(t\):

1. while quote \(j + 1\) exists and its time is \(\le t\), advance \(j\);
2. emit `quote_values[j]`, or `None` if \(j = -1\).

Step 1 looks like a nested loop, but across the whole run \(j\) increases at most \(m\) times. Total work is
\(n + m\) pointer moves: \(O(n + m)\) time and \(O(1)\) extra space. Repeated trade times need no special care: the
`while` simply does not advance.

**Tolerance.** The prevailing quote is the same; add one test: if \(t - q_j > \text{max\_age}\), where \(q_j\) is that
quote's time, emit `None`. Do not go looking for a replacement. Older quotes are older still, and the next quote
is in the future.

**Binary search instead.** `bisect.bisect_right(quote_times, t) - 1` is the same index, at \(O(\log m)\) per trade.
In CPython `bisect` is C code and the two-pointer loop is not, so the two run at about the same speed here; an
asymptotic advantage only shows when the per-step costs are comparable. Binary search is the right tool when
trades arrive one at a time or out of order.

### Sanity checks
- A trade before the first quote: `None`. A trade after the last quote: the last quote, however old.
- `max_age = 0` keeps only quotes stamped at exactly the trade's time.
- With no quotes the answer is all `None`; with no trades it is `[]`.

### Usual mistakes
- **Joining on the nearest quote.** In the example the trade at 19 would be marked against the quote from 20, a
  price that did not exist when the trade happened, and that often moved *because* of the trade. Every "edge"
  measured that way is partly the future leaking in: look-ahead bias. An as-of join only looks backwards.
- `bisect_left` instead of `bisect_right`, which turns "at or before" into "strictly before" and drops
  same-timestamp quotes.
- Restarting the quote scan from index 0 for every trade: \(O(nm)\).
- Joining the trade's exchange timestamp to the quote's receive timestamp. If the two clocks differ, even a
  correct join looks ahead.

### Follow-ups an interviewer asks next
- *Same-timestamp events: did the quote really come first?* With equal stamps you cannot know. Conservative
  research uses strictly-before, or lags the quotes by the feed latency.
- *A forward as-of join (first quote at or after)?* Useful for measuring what happened next (markouts); never for
  building a signal.
- *Many symbols in one file?* Group by symbol first (hash), then run the two-pointer join inside each group.
- *How would you test for leakage?* Delay the quotes by one tick. A clean pipeline gets slightly worse; one that
  was looking ahead collapses.
