## Why this matters
Research code runs over millions of ticks, thousands of instruments and hundreds of parameter settings. A
backtest that takes four hours instead of four seconds means a tenth of the experiments and a habit of not
checking things. And the quick fix for slow code is often a quiet bug: a join that peeks ahead, a rolling
statistic that drifts. The skill here is to look at a loop and know its cost before running it, and to know the
few structures that turn a quadratic scan into one pass.

## From zero

**Counting steps.** The cost of an algorithm is the number of basic operations it performs, as a function of the
input size \(n\). Big-O notation keeps the fastest-growing term and drops constants: \(3n^2 + 10n\) is
\(O(n^2)\). It tells you how the cost *scales*. Double \(n\): an \(O(n)\) algorithm takes twice as long, an
\(O(n^2)\) one four times as long, an \(O(\log n)\) one a single extra step.

| steps | \(n = 10^3\) | \(n = 10^5\) | \(n = 10^7\) |
|---|---|---|---|
| \(\log_2 n\) | 10 | 17 | 23 |
| \(n \log_2 n\) | \(10^4\) | \(1.7 \times 10^6\) | \(2.3 \times 10^8\) |
| \(n^2\) | \(10^6\) | \(10^{10}\) | \(10^{14}\) |

Pure Python manages roughly \(10^7\) simple steps a second. So at \(n = 10^5\), \(n^2\) is a quarter of an hour
and \(n \log n\) a fraction of a second.

**Reading the cost off code.** Steps in sequence **add**. A loop inside a loop **multiplies**: comparing every
pair of \(n\) items is \(n(n-1)/2\) comparisons, \(O(n^2)\). Halving the problem at each step gives a
**logarithm**: binary search in a sorted list of a million items takes 20 probes. Sorting costs \(O(n \log n)\).

**Hidden loops.** Many built-ins are loops in disguise. On a list, `x in xs`, `min(xs)`, `sum(xs)`, `xs.index(x)`,
`xs.count(x)`, `xs.pop(0)`, `xs.insert(0, x)` and the slice `xs[a:b]` are all \(O(n)\). One of them inside a
`for` is a quadratic algorithm that reads like a linear one.

**Space.** Count extra memory the same way. A *streaming* (online) algorithm reads each item once and keeps
\(O(1)\) or \(O(k)\) of state, so it works on data that does not fit in memory or has not arrived yet.

**Amortised cost.** Some operations are expensive occasionally but cheap on average. `list.append` sometimes
copies the whole list to grow it, but the capacity grows geometrically, so \(n\) appends cost \(O(n)\) in total:
\(O(1)\) *amortised*. The same argument, "every element is added once and removed at most once", bounds many
loops that look nested.

**The structures.**

- `list`: indexing, `append` and `pop()` at the end are \(O(1)\); anything at the front or in the middle is \(O(n)\).
- `dict` and `set` (hash tables): insert, delete and membership in \(O(1)\) on average. No order.
- `collections.deque`: \(O(1)\) at **both** ends.
- `heapq` (a binary heap in a list): the smallest element is `heap[0]`; push and pop are \(O(\log n)\). It is not
  sorted, and it cannot cheaply remove an element from the middle.
- A sorted list with `bisect`: search in \(O(\log n)\), but inserting shifts elements, \(O(n)\).

## The moves
1. **Running aggregate.** Carry a summary of everything so far (a sum, a count, a minimum) and update it in
   \(O(1)\). Prefix sums are the stored version: with \(S_j = x_0 + \dots + x_{j-1}\), any range sum is \(S_j - S_i\).
2. **Hashing.** Replace "search the list for it" by a dictionary lookup: have I seen this id, how many times has
   this value occurred.
3. **Sort first.** In sorted order only neighbours interact: duplicates sit together, overlaps become local,
   binary search becomes possible. You pay \(O(n \log n)\) once.
4. **Two pointers.** On sorted or time-ordered data, keep two indices that only move forward (or towards each
   other). Merging two sorted lists is the model: compare the heads, take the smaller, advance that pointer. The
   work is the number of pointer moves, \(O(n + m)\), even when the code has a loop inside a loop.
5. **Sliding window, monotonic deque.** When a window slides, a sum updates by add-and-subtract, but a max or
   min cannot be "subtracted". Keep only the values that could still become the extreme: one that is both older
   and worse than a newer value is useless forever.
6. **Heap.** For repeatedly taking the smallest (or largest) member of a collection that keeps changing: the
   next event in a simulator, the weakest of the current best.
7. **Divide and conquer.** Split in half, solve each half, combine. With a linear combine step,
   \(T(n) = 2T(n/2) + O(n) = O(n \log n)\) (merge sort). If only one half survives,
   \(T(n) = T(n/2) + O(1) = O(\log n)\) (binary search).
8. **Dynamic programming.** Choose a few states that summarise the past, and compute each state's best value
   from the previous step's. "The best that ends exactly here" is the simplest state there is.

## Worked example
**The best stretch.** Given daily PnL \(x_0, \dots, x_{n-1}\), find the largest total over any run of consecutive
days.

*Cubic.* Try every start \(i\) and end \(j\) and add up the run: \(O(n^3)\). For ten years of days (\(n = 2500\))
that is about \(2.6 \times 10^9\) additions.

*Quadratic.* With prefix sums each run's total is \(S_{j+1} - S_i\) in \(O(1)\): about 3 million pairs.

*Linear, as a running aggregate.* For a fixed end \(j\) the best start is the one with the smallest prefix sum
so far, so the answer is \(\max_j \big(S_{j+1} - \min_{i \le j} S_i\big)\): one pass carrying a running minimum.

*Linear, as dynamic programming.* Let \(B_j\) be the best total of a run that ends exactly on day \(j\). It either
extends the best run ending the day before or starts afresh:

$$B_j = \max(B_{j-1},\, 0) + x_j, \qquad \text{answer} = \max_j B_j .$$

For \(x = (2, -5, 3, 1, -2, 4, -1)\) this gives \(B = (2, -3, 3, 4, 2, 6, 5)\): the best stretch makes 6, from
\(3 + 1 - 2 + 4\).

## Common traps
- **`x in list` or `list.pop(0)` inside a loop.** Each is \(O(n)\). Use a `set` or `dict` for membership and a
  `deque` for a queue.
- **Growing a string with `s = s + piece`.** Each step can copy everything so far: \(O(n^2)\) in total. Collect
  the pieces in a list and join them once.
- **Benchmarking on friendly data.** A method that is fast on noise can be quadratic on a trend. Try sorted,
  reversed and constant inputs.
- **Float accumulation.** A rolling sum kept by adding the new value and subtracting the old one collects
  rounding error over millions of steps, and `0.1 + 0.2 == 0.3` is `False`. Never test floats for equality;
  recompute now and then or use `math.fsum`; keep prices in integer ticks when exactness matters.
- **Big-O is not the whole story.** `sorted` and `bisect.insort` run in C. A pure-Python structure with a better
  big-O can lose to them until \(n\) is large. Measure, then decide.
- **Look-ahead through a convenient join.** Matching each record to its *nearest* timestamp, or centring a
  "rolling" window on the current point, feeds the future into the past.

## Reading plan
1. MIT Quant Bible, §7.5, the last three questions: the two marked "(Systematic)" (the \(k\) largest elements;
   the pairs that sum to \(m\)) and the best single transaction. For each sketched answer, write down its time
   and space.
2. Bester, Interview Primer, question 7 with parts 7.a and 7.b (the missing number), then question 22 (anagrams
   with and without sorting) and question 26 (a duplicate by hashing or by sorting, and merge sort).
3. MIT Quant Bible, §7.3: the camera that holds one picture, and the running 30-minute minimum, which is left
   to the reader there.
4. Max Dama on Automated Trading, §4.8 (Toolbox), the part on fast online algorithms, then §5.3 (Pitfalls),
   "Timetravel".
5. Zhou, ch. 5.3 (Dynamic Programming): Dice game, World series, Dynamic dice game, Dynamic card game. The same
   "state plus recursion" idea, applied to games instead of arrays.
6. Palomar, Backtesting Portfolios: look-ahead bias among the "seven sins of quantitative investing".

Then work the problems in order, pressing **Complexity** before you submit: it plots your time and memory
against the reference.
