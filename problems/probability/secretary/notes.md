### The idea
With ranks only, the one thing a new candidate tells you is whether they are the best so far. Skip a first
stretch to learn what "good" looks like, then take the next best-so-far. The success probability falls out by
conditioning on where the true best sits. With values in view the tool changes to backward induction: keep a
number when it beats what the rest of the game is worth.

### Derivation
**Cutoff rule.** The best candidate is at position \(k\) with probability \(1/n\). If \(k < r\) they are thrown
away. If \(k \ge r\), you win exactly when you are still waiting as \(k\) arrives, that is, when nobody in
positions \(r, \dots, k-1\) was a best-so-far. That happens when the best of the first \(k - 1\) candidates
sits among the first \(r - 1\), and that best is equally likely to be anywhere in the first \(k-1\) positions:
probability \(\frac{r-1}{k-1}\). So

$$P_n(r) = \sum_{k=r}^{n} \frac1n \cdot \frac{r-1}{k-1} = \frac{r-1}{n}\left(\frac{1}{r-1} + \frac1r + \dots + \frac{1}{n-1}\right), \qquad P_n(1) = \frac1n .$$

**Best cutoff.** Subtract neighbours:

$$P_n(r+1) - P_n(r) = \frac1n\left(\frac1r + \frac{1}{r+1} + \dots + \frac{1}{n-1} - 1\right).$$

Raising \(r\) helps while that harmonic tail exceeds 1, so the best \(r\) is the smallest one whose tail
\(\frac1r + \dots + \frac1{n-1}\) is at most 1. Build the tail from \(r = n\) downwards: \(O(n)\). For large
\(n\) the tail is about \(\ln(n/r)\), giving \(r \approx n/e\) and \(P \approx \frac rn \ln\frac nr = \frac1e\).

**Values.** Let \(V_k\) be the value of the game when \(k\) draws are still to come, \(V_0 = 0\). Facing a
number \(x\) with \(k\) more to come, keeping pays \(x\) and discarding is worth \(V_k\), so keep iff
\(x \ge V_k\):

$$V_{k+1} = E[\max(X, V_k)] = V_k \cdot V_k + \int_{V_k}^{1} x\,dx = \frac{1 + V_k^2}{2} .$$

That gives \(0, \tfrac12, \tfrac58, \tfrac{89}{128}, \dots\); `stopping_value(n)` is \(V_n\) and the thresholds in
order of arrival are \(V_{n-1}, V_{n-2}, \dots, V_0\).

### Sanity checks
- \(P_n(1) = P_n(n) = 1/n\): taking the first or waiting for the last are both blind guesses.
- \(n = 100\): skip 37 and win with probability 0.3710, close to \(1/e \approx 0.3679\). The top is flat:
  skipping 30 gives 0.3647 and skipping 45 gives 0.3621.
- \(V_n\) creeps towards 1: \(V_{10} = 0.861\), \(V_{100} = 0.981\), and \(1 - V_n \approx \frac{2}{n + \ln n + 1.77}\). Someone
  who saw all the numbers in advance would get \(E[\max] = \frac{n}{n+1}\), so not knowing the future costs
  about \(1/n\).

### Usual mistakes
- Rejecting \(r\) candidates instead of \(r - 1\), which shifts every answer by one position.
- Quoting \(1/e\) and \(n/e\) for a finite \(n\); for \(n = 100\) the cutoff is 38, not 37.
- Replacing \(\frac{r-1}{k-1}\) by something about candidate \(k\). The condition is about the candidates before \(k\).
- Follow-up: comparing every number with \(\tfrac12\), or returning \(E[\max]\).

### Follow-ups an interviewer asks next
- Is a cutoff rule the best of all possible rules? (Yes. A best-so-far at position \(k\) is the overall best with probability \(k/n\), which rises with \(k\), while the value of waiting falls, so the two cross once.)
- You see the values but still want the probability of picking the largest? (Thresholds again; the win probability tends to about 0.580.)
- Ranks only, but minimise the expected rank of your pick? (Backward induction on relative rank; the expected rank tends to about 3.87 however large \(n\) is.)
- Why does the full-information threshold rise as more draws remain? (More draws left makes waiting worth more.)
