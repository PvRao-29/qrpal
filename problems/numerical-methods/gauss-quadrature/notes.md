### The idea
\(n\) nodes and \(n\) weights are \(2n\) free parameters, enough to match the integrals of \(1, x, \dots,
x^{2n-1}\). The matching nodes are the roots of the degree-\(n\) polynomial \(p_n\) orthogonal for the weight
function: dividing any polynomial \(f\) of degree \(\le 2n - 1\) by \(p_n\) gives \(f = q\,p_n + r\) with
\(\deg q, \deg r < n\); \(\int q\,p_n = 0\) by orthogonality and \(q\,p_n\) vanishes at the nodes, so the rule
only has to integrate \(r\) exactly, which an interpolatory rule on \(n\) points does.

### Derivation
**Legendre.** Weight 1 on \([-1, 1]\): \(P_0 = 1\), \(P_1 = x\), \((k+1)P_{k+1} = (2k+1)x P_k - k P_{k-1}\).
The roots are close to \(\cos\!\big(\pi (i - \tfrac14)/(n + \tfrac12)\big)\), so Newton from there converges in
a few steps, with \(P_n'(x) = n\,(P_{n-1} - xP_n)/(1 - x^2)\). The weights are
\(w_i = 2/\big((1 - x_i^2)\,P_n'(x_i)^2\big)\).

**Hermite for \(N(0,1)\).** The orthonormal polynomials \(q_k = \text{He}_k/\sqrt{k!}\) satisfy
\(x\,q_k = \sqrt{k+1}\,q_{k+1} + \sqrt{k}\,q_{k-1}\). In matrix form the nodes are the eigenvalues of the
tridiagonal Jacobi matrix with zero diagonal and off-diagonals \(\sqrt1, \sqrt2, \dots, \sqrt{n-1}\) (the
Golub–Welsch view). Find them by bisection with a Sturm count (the number of negative pivots in the \(LDL^T\)
factorisation of \(J - \lambda I\) is the number of eigenvalues below \(\lambda\)), polish with Newton using
\(q_n' = \sqrt n\,q_{n-1}\), and take \(w_i = 1/\big(n\,q_{n-1}(x_i)^2\big)\). For \(X \sim N(\mu, \sigma^2)\),
\(E f(X) \approx \sum w_i f(\mu + \sigma x_i)\).

**Physicists' tables** are for \(e^{-t^2}\): nodes \(t_i = x_i/\sqrt2\) and weights \(\sqrt\pi\,w_i\).

### Sanity checks
- Two-point Legendre: \(\pm 1/\sqrt3\), weights 1. Two-point Hermite: \(\pm 1\), weights \(\tfrac12\) (it matches
  \(E Z^2 = 1\) and \(E Z^3 = 0\)).
- Weights are positive and sum to the total mass (2, or 1).
- \(E\,e^{Z}\) with two points is \(\cosh 1 = 1.543\) against \(e^{1/2} = 1.649\); with 20 points it is exact to
  15 digits. A call payoff converges far more slowly, because of the kink at the strike: split the integral at the
  kink, or price the smooth part in closed form.

### Usual mistakes
- Using the physicists' nodes and weights for a standard normal without the \(\sqrt2\) and \(\sqrt\pi\).
- Evaluating \(P_n\) or \(\text{He}_n\) from expanded coefficients: the coefficients of \(P_{20}\) reach \(1.5 \times 10^6\)
  with alternating signs, and roots found from them are off by \(10^{-12}\) or more.
- Newton from evenly spaced starting points: it can converge to the same root twice.
- Forgetting that the outer weights are tiny but still matter for tail-heavy integrands like \(e^{aX}\).

### Follow-ups an interviewer asks next
- How accurate is an \(n\)-point rule? (The error is \(f^{(2n)}(\xi)\) times a constant that falls off like
  \(4^{-n}\); for analytic \(f\) the error decays geometrically in \(n\).)
- A two-dimensional normal expectation? (Tensor product of 1D rules after a Cholesky rotation: \(n^2\) points;
  sparse grids in higher dimensions; beyond a handful of dimensions, quasi-Monte Carlo.)
- Gauss–Laguerre? (Weight \(e^{-x}\) on \([0, \infty)\): exponential waiting times, Laplace transforms.)
