### The idea
Split the states into transient and absorbing and reorder so that \(P = \begin{pmatrix} Q & R \\ 0 & I \end{pmatrix}\).
\(Q\) moves the chain among transient states, \(R\) is the one-step exit. Every question about absorption is a
linear system in \(I - Q\).

### Derivation
Condition on the first step from a transient state \(s\).

Time: \(t_s = 1 + \sum_{u} Q_{su}\,t_u\), so \((I - Q)\,t = \mathbf{1}\).

Exit: \(b_{sa} = R_{sa} + \sum_{u} Q_{su}\,b_{ua}\), so \((I - Q)\,B = R\).

Both are read off the fundamental matrix

$$N = (I - Q)^{-1} = I + Q + Q^2 + \dots, \qquad t = N\mathbf{1}, \qquad B = NR .$$

\(N_{su}\) is the expected number of visits to \(u\) starting from \(s\) (the start counts as a visit), which is
why summing a row gives the time. Because absorption is certain, \(Q^k \to 0\) and the inverse exists. For one
start you only need row \(s\) of \(N\): solve \((I - Q)^{\mathsf T} v = e_s\), then \(t_s = \sum_u v_u\) and
\(b_{sa} = \sum_u v_u R_{ua}\).

Elimination costs \(O(m^3)\) and does not care how slowly the chain mixes; pushing the distribution forward
costs \(O(m^2)\) per step and needs a multiple of the expected absorption time in steps.

### Sanity checks
- One transient state with exit probability \(p\): \(t = 1/p\).
- Each row of \(B\) sums to 1.
- Distinct run of six on a d6: \(416/5 = 83.2\) rolls. From a run of five it is still \(64.8\), because one
  repeat usually destroys most of the run.
- Octahedron ants: A moves first yet wins only \(2/5\). A's first move must land next to B, which hands B the
  first real chance. The game lasts 6 moves on average.

### Usual mistakes
- Leaving absorbing rows in the system: \(I - P\) is singular.
- Assuming the absorbing states are numbered last.
- Dropping a transient self-loop, or treating a state with a large self-loop as absorbing.
- Off by one: the step that enters the absorbing state counts, the start does not.

### Follow-ups an interviewer asks next
- Variance of the absorption time? (\((2N - I)\,t - t \circ t\), with \(\circ\) the entrywise product.)
- Expected time given that the chain ends in \(a\)? (Reweight: \(\tilde Q_{su} = Q_{su}\,b_{ua}/b_{sa}\), then solve as before.)
- What if some states cannot reach an absorbing state? (\(I - Q\) is singular; times are infinite there.)
- Thousands of states? (Use sparsity: banded or iterative solvers; the chain is rarely dense.)
