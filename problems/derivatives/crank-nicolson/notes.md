### The idea
Replace derivatives by differences on a grid and march from the payoff backwards in calendar time (forwards in
\(\tau\)). The explicit scheme evaluates the spatial operator at the old time: cheap, but it blows up unless
\(\Delta\tau \lesssim \Delta S^2/(\sigma S)^2\). Crank–Nicolson averages the operator between old and new time, which makes the
time discretisation second order and unconditionally stable, at the cost of solving a tridiagonal system per
step, which the Thomas algorithm does in \(O(M)\).

### Derivation
Central differences \(V_S \approx (V_{j+1} - V_{j-1})/(2\Delta S)\), \(V_{SS} \approx (V_{j+1} - 2V_j + V_{j-1})/\Delta S^2\) with \(S = j\Delta S\) give the
coefficients \(a_j, b_j, c_j\) (the \(\Delta S\) cancels). The theta scheme is \((V^{n+1} - V^n)/\Delta\tau = \theta LV^{n+1} + (1 - \theta)LV^n\).
At \(j = 1\) and \(j = M - 1\) the neighbours \(V_0^{n+1}\), \(V_M^{n+1}\) are known, so \(\theta\Delta\tau\,a_1V_0^{n+1}\) and \(\theta\Delta\tau\,c_{M-1}V_M^{n+1}\)
move to the right-hand side. Thomas: forward-eliminate the sub-diagonal
(\(c'_j = c_j/(b_j - a_jc'_{j-1})\), \(d'_j = (d_j - a_jd'_{j-1})/(b_j - a_jc'_{j-1})\)), then back-substitute. The boundary at
\(S_{max}\) uses the deep-in-the-money asymptote (forward value) for a call; at \(S = 0\) the PDE itself says
\(V_\tau = -rV\).

### Sanity checks
- \(\Delta S = 1\), \(\Delta\tau = 1/400\): 10.4481 vs 10.4506. Halving both: 10.4500, the error divided by 4.
- The strike on a node (here \(K/\Delta S\) is an integer) gives cleaner convergence; a strike between nodes makes the
  error oscillate as the grid changes, like the CRR wobble.
- Explicit with \(M = 60\), \(N = 200\) is stable (\(\sigma^2M^2\Delta\tau = 0.72 < 1\)); with \(M = N = 100\) (\(\sigma^2M^2\Delta\tau = 4\)) the
  price comes out as \(2 \times 10^{21}\). Crank–Nicolson on the same grid is fine.

### Usual mistakes
- Using the boundary value at the old time level for the implicit part.
- Forgetting the \(-rV\) term, or the \(q\) in the drift and in the call's upper boundary.
- Solving with a dense matrix (\(O(M^3)\)) or a generic solver each step.
- Taking the nearest node instead of interpolating, which adds an \(O(\Delta S)\) error.

### Follow-ups an interviewer asks next
- *Why does CN produce wiggles in gamma near the strike?* Its amplification factor tends to \(-1\) for high frequencies,
  so the payoff's kink is not damped; two or four fully implicit half-steps first (Rannacher) fix it.
- *American put?* Apply \(V \ge \text{payoff}\) at each step: projected SOR, or the Brennan–Schwartz trick in the Thomas
  back-substitution.
- *Why log-space?* In \(x = \ln S\) the coefficients are constant, the grid is uniform in relative moves, and the
  boundary at zero disappears.
