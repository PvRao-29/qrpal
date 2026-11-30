### The idea
A one-step method replaces the solution over one step by a formula that matches its Taylor series to some order.
Euler matches to first order, RK4 to fourth. Accuracy is one question; **stability** is another: applied to
\(y' = -\lambda y\), each method multiplies \(y\) by a fixed factor \(R(h\lambda)\) per step, and if
\(|R| > 1\) the numerical solution grows even though the true one decays.

### Derivation
**Orders.** \(y(t + h) = y + h y' + \tfrac{h^2}{2} y'' + \dots\). Euler keeps the first two terms, so it errs by
\(O(h^2)\) per step and \(O(h)\) after \(t_1/h\) steps. RK4's four slopes are combined so that the expansion is
matched through \(h^4\): local error \(O(h^5)\), global \(O(h^4)\). Halving \(h\) halves Euler's error and divides
RK4's by 16.

**Stability.** On \(y' = -\lambda y\) with \(z = h\lambda\):

$$R_{\text{Euler}}(z) = 1 - z, \qquad R_{\text{RK4}}(z) = 1 - z + \tfrac{z^2}{2} - \tfrac{z^3}{6} + \tfrac{z^4}{24},
\qquad R_{\text{backward}}(z) = \frac{1}{1 + z}.$$

Euler is stable only for \(z \le 2\), RK4 for \(z \lesssim 2.785\), backward Euler for every \(z > 0\). The
decay equation's solution is the smooth \(\approx \cos t\) plus a transient \(e^{-\lambda t}\) that dies almost
instantly; an explicit method must still resolve the transient's time scale \(1/\lambda\) to stay stable. That
mismatch of time scales is stiffness.

**Backward Euler for the decay equation.** \(y_{k+1} = y_k - h\lambda (y_{k+1} - \cos t_{k+1})\) is linear in
\(y_{k+1}\):

$$y_{k+1} = \frac{y_k + h\lambda \cos t_{k+1}}{1 + h\lambda}.$$

For nonlinear \(f\) each step needs a Newton solve.

**The oscillator.** Euler's step matrix \(\begin{pmatrix}1 & h\\ -h & 1\end{pmatrix}\) (for \(\omega = 1\)) has
determinant \(1 + h^2 > 1\): every step rotates by \(\arctan h\) and stretches by \(\sqrt{1 + h^2}\), so the orbit
spirals outward and energy grows.

### Sanity checks
- Logistic growth from \(\tfrac12\) with \(r = K = 1\): \(y(1) = 1/(1 + e^{-1}) = 0.7311\).
- \(\lambda = 50\), \(h = 0.05\): \(1 - z = -1.5\), so Euler's error grows by 1.5 per step: \(1.5^{20} \approx
  3300\), matching the 3325.
- RK4 at the same step is stable (\(R(2.5) = 0.65\)), but at \(\lambda = 300\), \(h = 0.01\) (\(z = 3\)) it is
  not (\(R(3) = 1.375\)).

### Usual mistakes
- Evaluating all four RK4 stages at time \(t_k\): harmless for autonomous systems, wrong for the decay equation.
- Accumulating time as `t += h` in a long run instead of \(t_k = k h\) (rounding drift; small but avoidable).
- Updating the components of a system one at a time, so that the second component uses the new first one.
- Blaming the step size for instability that is really stiffness: the fix is an implicit method, not ever
  smaller explicit steps.

### Follow-ups an interviewer asks next
- Choose the step automatically? (Embedded pairs such as Dormand–Prince 5(4) estimate the local error from two
  orders at little extra cost and adapt \(h\).)
- Long-run energy conservation for the oscillator? (Use a symplectic method such as velocity Verlet; RK4 slowly
  loses energy, Euler gains it.)
- Euler–Maruyama for an SDE? (The stochastic analogue of Euler: weak order 1, strong order 1/2; the drift of an
  OU process brings the same stiffness constraint \(h\theta < 2\).)
