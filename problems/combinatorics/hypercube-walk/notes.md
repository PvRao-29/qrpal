### The idea
The cube looks the same from every vertex at the same distance from the target, so only the distance matters. It
moves down with probability \(i/d\) (flip one of the \(i\) wrong coordinates) and up with probability \((d-i)/d\). A chain on
a line that moves one step at a time (birth-death) is solved by one-dimensional recursions, and the clean ones go
"one level at a time".

### Derivation
**Hitting time.** Let \(t_i\) = expected time to get from distance \(i\) to \(i - 1\). One step; with probability \((d-i)/d\) you
went up and must come back down twice:

$$t_i = 1 + \frac{d-i}{d}(t_{i+1} + t_i) \;\Longrightarrow\; t_i = \frac{d + (d-i)\,t_{i+1}}{i}, \qquad t_d = 1,$$

and \(E[\text{hit from } s] = t_1 + \dots + t_s\). Closed form: \(t_i = \sum_{j \ge i}\binom dj / \binom{d-1}{i-1}\). Since \(t_1 = 2^d - 1\) (the return
time to the target is \(2^d\), the inverse of its stationary probability), even a neighbour of the target is about \(2^d\)
steps away; the opposite corner costs only a factor \(1 + 1/d + O(1/d^2)\) more.

**Escape.** For a birth-death chain started at 1, \(P(\text{reach } d \text{ before } 0) = 1/\sum_{k=0}^{d-1}\rho_k\) with
\(\rho_k = \prod_{j \le k}\frac{\text{down}_j}{\text{up}_j} = 1/\binom{d-1}{k}\). The sum is \(2 + 2/(d-1) + \dots \to 2\), so the escape probability tends to
\(1/2\): the first step back home is the main way to fail. Electrically, \(P = 1/(d\,R_{\text{eff}})\), with
\(R_{\text{eff}} = \sum_k 1/\big(\binom dk (d-k)\big)\) (layers of edges in series).

**Absorbing at both ends.** Expected visits to \(j\) before absorption, from \(w\), for a birth-death chain with scale
\(S(i) = \sum_{k<i}\rho_k\) and \(R(i) = \sum_{k \ge i}\rho_k\): \(G(w,j) = S(\min)R(\max)/(S(d)\,\text{up}_j\,\rho_j)\). Sum over \(j\). Every term
is positive.

### Sanity checks
- Square: 4; cube: 10; \(d = 1\): 1. Neighbour on the cube: 7.
- The hitting time from distance 1 is \(2^d - 1\), whatever \(d\).
- Escape: 1, 1/2, 2/5, 3/8 for \(d = 1, 2, 3, 4\).

### Usual mistakes
- Solving the \((d+1)\)-state linear system by Gaussian elimination in floats: the solution grows like \(2^d\) while the
  equations have \(O(1)\) coefficients; for \(d \approx 100\) the result is noise. The one-level-at-a-time recursion adds
  positive numbers only.
- Treating the distance as a symmetric walk (it drifts toward \(d/2\)).
- Forgetting that the walk must actually leave the start: escape probability counts from the first step.

### Follow-ups an interviewer asks next
- *Mixing time of the lazy hypercube walk?* About \(\frac12 d\ln d\) steps (a coupon-collector argument: every coordinate
  must have been touched).
- *Expected return time to the start?* \(2^d\) (stationary distribution is uniform).
- *Commute time between opposite corners?* \(2|E|R_{\text{eff}} = d\,2^d R_{\text{eff}}\), twice the hitting time by symmetry.
