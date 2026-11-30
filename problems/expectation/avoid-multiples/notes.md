### The idea
Three observations. Only a roll made within six of a multiple carries any risk; every other roll is free and
should always be taken. Getting past a multiple costs at least a \(\tfrac16\) chance of losing everything, which
caps what continuing can ever be worth. And the stake grows with the total while that cap grows no faster, so
far enough out a risky roll cannot pay. That gives backward induction a place to start.

### Derivation
Say the total \(n\) is in **block** \(k\) when \(km < n < (k+1)m\), let \(d = (k+1)m - n\) be the distance to the
next multiple, and call \(n\) **risky** when \(d \le 6\). Let \(V(n)\) be the value of holding \(n\).

**Step 1: free rolls.** If \(d \ge 7\) a roll cannot lose and it raises the total, so \(V(n) > n\): never stop.

**Step 2: a ceiling on \(V\).** Whatever you do, your total gets past a multiple only if the dice jump over it.
The roll that reaches or passes the multiple starts at a distance \(d \le 6\) and shows \(d\) or more; it shows
exactly \(d\) with probability \(\tfrac{1}{7-d} \ge \tfrac16\). So each multiple is survived with probability at
most \(\tfrac56\), and from block \(k\) the expected number of further multiples you pass is at most
\(\tfrac56 + (\tfrac56)^2 + \dots = 5\). The payout is below the first multiple you do not pass:

$$V(n) \le (k+1)m - 1 + 5m = (k+6)\,m - 1 \qquad (n \text{ in block } k).$$

**Step 3: where stopping is certainly right.** At a risky total a roll loses with probability exactly
\(\tfrac16\) (the face \(d\)) and otherwise leaves you in block \(k\) or \(k+1\), so it is worth at most
\(\tfrac56\big((k+7)m - 1\big)\). Stopping pays \(n \ge (k+1)m - 6\), and

$$(k+1)m - 6 \;\ge\; \tfrac56\big((k+7)m - 1\big) \iff k \ge 29 + \frac{31}{m}.$$

For \(m \ge 6\) that is every block from 35 on: there you stop exactly at the risky totals.

**Step 4: backward induction.** Put \(V(n) = n\) on the six risky totals \(36m - 6, \dots, 36m - 1\) and
\(V = 0\) on every multiple. For \(n = 36m - 7\) down to 1,

$$V(n) = \max\Big(n,\ \tfrac16 \sum_{j=1}^{6} V(n+j)\Big),$$

and the game is worth \(\tfrac16 \sum_{j=1}^{6} V(j)\). Stop at \(n\) when \(n\) is the larger term (or equal).
Above \(36m\), steps 1 and 3 decide directly: stop exactly when the total is risky.

**Why stop at 24 but roll at 27 (\(m = 10\))?** From 24 no face clears 30: a 6 lands on it and anything else
leaves you short of it, still at risk. From 27 half the faces clear it, into totals where the next rolls are
free (31 is worth 35.8). Walking up to a multiple from distance \(d\) and over it costs a total risk of
\(\tfrac16 (\tfrac76)^{d-1}\): 17% from distance 1, 36% from distance 6. So the risky totals **furthest** from
the multiple are the ones to stop on. For \(m = 10\) you stop at 24, 25 and at every risky total from 34 on;
at 26 to 29 you roll.

### Sanity checks
- Move the boundary. Starting from block 35, 60 or 90 gives the same exact fractions for every \(m\) from 6 to
  40. If your answer changes with the cut-off, the cut-off is wrong.
- \(m = 10\): \(\tfrac{162331123011053862884431}{12281884428929630994432} \approx 13.2171\). \(m = 6\): 7.2215.
  For \(20 \le m \le 40\) the value is close to \(1.56\,m - 2.4\).
- With \(m = 10\) the optimal player ends with nothing 55% of the time and collects about 29 otherwise.
- Simpler rules cost money. "Stop at the first risky total" earns 5.56. The best rule of the form "stop at
  risky totals from \(a\) on" earns 13.08 (\(a = 24\)); the last 0.14 comes from rolling at 26 to 29.
- The bound of step 3 is crude. Once you know every risky total in the far blocks is a stop, the ceiling there
  drops to \((k+2)m - 1\), and repeating step 3 block by block downwards proves stopping for all
  \(k > 4 + \tfrac{31}{m}\).

### Usual mistakes
- Cutting the table off at an arbitrary total with no argument, and not checking that the answer is stable.
- Assuming a single threshold. The stop region has gaps.
- Comparing only with one more roll. Rolling at 27 is right because of what you can do after clearing 30.
- Saying "always stop" far out. At 1,000,003 with \(m = 10\) the next roll is free.
- Treating the starting total 0 as a losing multiple.

### Follow-ups an interviewer asks next
- Are there exact ties? (Yes, \(m = 7\) at 15 to 20: the six totals after \(n\) sum to \(6n + 21\), the one you
  lose is 21, so rolling is worth exactly \(n\).)
- What changes for \(m < 6\)? (Every total is risky and a roll can reach two multiples. The ceiling argument
  still works, since every roll then risks at least \(\tfrac16\).)
- Where else does this come up? (Any dynamic programme on an unbounded grid, such as an American option on
  an unbounded price range: you need a far boundary justified by a bound, and a check that moving it does
  not move the answer.)
