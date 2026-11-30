### The idea
The only thing that matters about the past is the length of the current streak. That makes it a Markov chain on
states \(0, 1, \dots, k\), and "expected time to reach \(k\)" is a first-step computation.

### Derivation
Let \(E_j\) be the expected number of trials to first reach a streak of \(j\), starting from nothing. To reach
\(k\) you must first reach \(k-1\), then make one more trial. With probability \(p\) you are done; otherwise the
streak is gone and you face the whole problem again:

$$E_k = E_{k-1} + 1 + (1-p)\,E_k \quad\Longrightarrow\quad E_k = \frac{E_{k-1} + 1}{p}, \qquad E_0 = 0.$$

Unrolling, \(E_k = \sum_{j=1}^{k} p^{-j}\), a geometric sum:

$$E_k = \frac{1 - p^k}{(1-p)\,p^k}.$$

With \(p = 1/6\): \(E_1 = 6\), \(E_2 = 6 + 36 = 42\). With a fair coin, \(E_k = 2^{k+1} - 2\).

### Why 42 and not 36
A specific pair of rolls is "66" with probability \(1/36\), so the pattern *occurs* once per 36 rolls on average.
But occurrences of 66 clump: after 66, one more six gives another. Clumped occurrences mean longer gaps
between clumps, so the *first* one takes longer than 36 on average. A pattern that cannot overlap itself, such as
65, takes exactly 36.

### Any face
The first roll always starts a run of length 1. After that, each roll extends the run with probability \(1/n\)
and otherwise starts a **new run of length 1** (not 0). So you need a streak of \(k-1\) "matches":

$$1 + E_{k-1}\big(p = \tfrac1n\big) = 1 + \sum_{j=1}^{k-1} n^{j} = \frac{n^k - 1}{n - 1}.$$

By symmetry this is also \(E_k(1/n)\) divided by \(n\): the specific-face wait is exactly \(n\) times longer.

### Usual mistakes
- Answering \(1/p^k\): that is the mean gap between occurrences, not the wait for the first one.
- Resetting the any-face chain to "no streak" on a mismatch. The mismatching roll is itself a streak of one.
- Simulating. The tolerance is tight on purpose; interviewers want the recursion.

### Follow-ups an interviewer asks next
- Variance of the waiting time? (Condition the same way on the second moment.)
- Expected wait for a general pattern such as HTH? (Sum \(p^{-j}\) over every \(j\) where the length-\(j\) prefix
  equals the length-\(j\) suffix: the Conway / martingale "casino" argument.)
- Probability that HHH shows up before THH? (\(1/8\): HHH must be the first three flips.)
