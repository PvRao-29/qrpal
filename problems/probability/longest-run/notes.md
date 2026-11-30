### The idea
"There is a run somewhere" is a union of overlapping events, one per starting position, and overlapping events
are hard to add. Cut it into pieces that cannot overlap: the trial at which a run of \(r\) is completed **for
the first time**. Those pieces are disjoint, so their probabilities add, and a sum of non-negative terms keeps
its relative accuracy however small it is.

### Derivation
Let \(P_m\) be the probability of a run of at least \(r\) within the first \(m\) trials. \(P_m = 0\) for
\(m < r\) and \(P_r = p^r\). For \(m > r\), the first run is completed exactly at trial \(m\) when three things
happen:

1. trials \(m-r+1, \dots, m\) are all successes: probability \(p^r\);
2. trial \(m - r\) is a failure, probability \(1 - p\) (a success there would have completed a run at trial \(m-1\));
3. the first \(m - r - 1\) trials contain no run: probability \(1 - P_{m-r-1}\).

The three statements are about disjoint sets of trials, so they are independent:

$$P_m = P_{m-1} + \big(1 - P_{m-r-1}\big)(1-p)\,p^r .$$

One pass, \(O(n)\) time. While \(m \le 2r\) the factor \(1 - P_{m-r-1}\) is exactly 1, which gives a closed form:

$$P_n = p^r\big(1 + (n - r)(1 - p)\big) \qquad (r \le n \le 2r).$$

**Why not the complement.** \(Q_m = 1 - P_m\) obeys \(Q_m = Q_{m-1} - (1-p)p^r Q_{m-r-1}\), which is just as
short, but \(1 - Q_n\) is a difference of two numbers that agree to 16 digits when \(P_n < 10^{-16}\).

**Another state.** The Markov chain on "current run length" \(0, \dots, r-1\) plus an absorbing state also
works, in \(O(nr)\), provided you add up the mass that enters the absorbing state rather than subtracting the
rest from 1.

**Longest run.** \(\{L \ge r\}\) is the event "a run of at least \(r\)", so the tail-sum formula gives
\(E[L] = \sum_{r=1}^{n} P(L \ge r) = \sum_{r=1}^{n} \texttt{prob\_run}(n, r, p)\).

### Sanity checks
- \(r = 1\) gives \(1 - (1-p)^n\); \((5, 3, \tfrac16)\) gives \(\tfrac{1}{216}\big(1 + 2 \cdot \tfrac56\big) = \tfrac1{81}\).
- While the answer is small it is close to the closed form: \(76/6^{10} \approx 1.2569 \times 10^{-6}\) for ten
  sixes in a hundred rolls. Read it as \(n - r\) places where a "failure, then \(r\) successes" block can sit,
  plus the run that starts at trial 1.
- When it is not small, \(P_n \approx 1 - e^{-n(1-p)p^r}\).
- A fair coin's longest run of heads is about \(\log_2 n - \tfrac23\): 6.98 for 200 flips, with a standard
  deviation near 1.9 that does not grow with \(n\). 200 flips contain a run of six or more heads 80% of the time.

### Usual mistakes
- \((n - r + 1)\,p^r\): adding the overlapping windows. It is too big by about the factor \(1/(1-p)\).
- Leaving out the failure in step 2, which counts a run of \(r + 1\) twice.
- Using \(P_{m-r}\) instead of \(P_{m-r-1}\).
- Returning \(1 - Q_n\) and getting `0.0` for the small cases.

### Follow-ups an interviewer asks next
- Expected number of trials until the first run of \(r\)? (\(\frac{1 - p^r}{(1-p)\,p^r}\); see the streak problem in Markov chains.)
- A run of \(r\) heads **or** \(r\) tails in \(n\) fair flips? (Mark each flip after the first "same as the one before": a run of \(r - 1\) marks in \(n - 1\) fair trials.)
- How does the longest run grow with \(n\)? (Like \(\log_{1/p}\big(n(1-p)\big)\): the \(r\) at which \(n(1-p)p^r\) is about 1.)
- \(P(L = r)\) exactly? (\(P(L \ge r) - P(L \ge r+1)\); a subtraction, but this time of numbers that are not close.)
