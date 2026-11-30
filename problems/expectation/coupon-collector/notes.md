### The idea
Break the wait into stages. While \(k\) faces have been seen, every roll is a fresh trial that shows a new face
with probability \(\frac{n-k}{n}\), so the stage is a geometric wait. Expectations of the stages add.

### Derivation
**All faces.** Stage \(k\) (from \(k\) to \(k+1\) distinct faces) lasts \(\frac{n}{n-k}\) rolls on average:

$$E = \sum_{k=0}^{n-1} \frac{n}{n-k} = n\Big(1 + \frac12 + \dots + \frac1n\Big) = n H_n.$$

**Distinct faces in \(m\) rolls.** Use an indicator per face. Face \(j\) is missed by all \(m\) rolls with
probability \((1 - \tfrac1n)^m\), so

$$E[\text{distinct}] = n\Big(1 - \big(1 - \tfrac1n\big)^m\Big).$$

**Unequal probabilities.** Stages no longer work, because the chance of something new depends on *which* types
you hold. Let \(T_i\) be the draw on which type \(i\) first appears; we want \(E[\max_i T_i]\). For a set \(J\)
of types, \(\min_{i \in J} T_i\) is the wait for *any* type in \(J\): geometric with mean \(1/P_J\), where
\(P_J = \sum_{i \in J} p_i\). The max-min identity (inclusion-exclusion) gives

$$E[\max_i T_i] = \sum_{\emptyset \ne J} (-1)^{|J|+1}\, \frac{1}{P_J}.$$

The alternative is a DP over the set \(S\) already collected:
\(E_S = \big(1 + \sum_{i \notin S} p_i E_{S \cup \{i\}}\big) / \sum_{i \notin S} p_i\). Both cost \(O(2^m)\) up to a
factor \(m\).

### Sanity checks
- A d6 takes \(6 \cdot \tfrac{49}{20} = 14.7\) rolls. The last face alone costs 6 of them.
- \(n H_n \approx n \ln n + 0.577\,n + \tfrac12\); for \(n = 6\) that gives 14.71.
- Ten rolls of a d6 show about 5.03 distinct faces; \(m = n\) rolls show roughly \(n(1 - 1/e) \approx 0.63\,n\).
- Two coupons with probabilities \(p, q\): \(\tfrac1p + \tfrac1q - 1\). For 0.25 and 0.75 that is \(\tfrac{13}{3}\).
  The eleven two-dice sums take 61.2 rolls, dominated by waiting for both 2 and 12 (each \(\tfrac{1}{36}\)).

### Usual mistakes
- Stopping the harmonic sum one term early or late (\(n H_{n-1}\) forgets the free first roll).
- Answering \(\sum 1/p_i\) for unequal coupons: the waits overlap, so that overcounts (4 instead of 3 for a coin).
- Reusing "stages" with unequal probabilities; the stage lengths are no longer geometric with a fixed rate.

### Follow-ups an interviewer asks next
- Variance of the equal-probability wait? (Independent geometrics: \(\sum_k \frac{1-p_k}{p_k^2}\) with
  \(p_k = \frac{n-k}{n}\); about \(\frac{\pi^2}{6} n^2\).)
- Probability that \(m\) rolls show every face? (Inclusion-exclusion: \(\sum_j (-1)^j \binom{n}{j} (1 - \tfrac{j}{n})^m\).)
- Rolls until every face has appeared twice? (No stage shortcut; use a Markov chain on the counts or the
  Poissonisation integral.)
- How many rolls before a repeat is likely? (The birthday problem: about \(1.18\sqrt{n}\) for 50%.)
