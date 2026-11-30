### The idea
At a constrained optimum you cannot improve by moving *along* the constraint. That happens exactly when the
gradient of the objective is a multiple of the gradient of the constraint: \(\nabla f = \lambda \nabla g\). In
words, the "bang per buck" is the same in every coordinate, and \(\lambda\) is that common value.

### Derivation
**Log utility.** \(\mathcal L = \sum_i a_i \ln x_i - \lambda\left(\sum_i p_i x_i - B\right)\). Setting
\(\partial\mathcal L/\partial x_i = 0\):

$$\frac{a_i}{x_i} = \lambda\,p_i \quad\Longrightarrow\quad p_i x_i = \frac{a_i}{\lambda}.$$

The left side is the money spent on good \(i\). Summing over \(i\) and using the budget: \(B = \sum_i a_i/\lambda\),
so \(\lambda = \sum_i a_i / B\) and

$$x_i = \frac{a_i}{\sum_j a_j}\cdot\frac{B}{p_i}.$$

You spend the fraction \(a_i/\sum_j a_j\) of the budget on good \(i\), **whatever the prices are**. Prices only
convert money into quantity. The objective is concave and the constraint is linear, so this stationary point is
the maximum.

**Shadow price.** Substituting back, \(V(B) = \sum_i a_i \ln\!\left(\dfrac{a_i B}{p_i \sum_j a_j}\right)\), so

$$\frac{dV}{dB} = \frac{\sum_i a_i}{B} = \lambda .$$

This is general (the envelope theorem): the multiplier is the rate at which the optimum improves when the
constraint is relaxed.

**Minimum variance.** \(\mathcal L = \sum_i s_i^2 w_i^2 - \lambda\left(\sum_i w_i - 1\right)\) gives
\(2 s_i^2 w_i = \lambda\), so \(w_i \propto 1/s_i^2\):

$$w_i = \frac{1/s_i^2}{\sum_j 1/s_j^2}, \qquad \text{minimum variance} = \frac{1}{\sum_j 1/s_j^2}.$$

### Sanity checks
- Two goods with equal weights and prices 1 and 2, budget 12: spend 6 on each, so quantities 6 and 3.
- Scaling every \(a_i\) by the same factor leaves the allocation unchanged but scales \(\lambda\).
- Two assets with volatilities 10% and 20%: weights 80% and 20%, not 2 to 1. The mix has volatility
  \(1/\sqrt{100 + 25} = 8.9\%\), below either asset alone.
- \(n\) assets with equal volatility \(s\): equal weights, variance \(s^2/n\).

### Usual mistakes
- Weights proportional to \(1/s_i\) (inverse volatility) instead of \(1/s_i^2\) (inverse variance). Inverse
  volatility equalises risk contributions; it does not minimise variance.
- Letting the price into the budget share: \(x_i \propto a_i/p_i\) is right, \(x_i \propto a_i/p_i^2\) or
  \(x_i \propto a_i\) is not.
- Forgetting to check that the stationary point is a maximum (concavity) or that it is feasible (\(x_i > 0\)).
- Reporting \(\lambda\) with the wrong sign or scale because the Lagrangian was written differently. Tie it to
  its meaning, \(dV/dB\), and the ambiguity disappears.

### Follow-ups an interviewer asks next
- Correlated assets? (\(w \propto \Sigma^{-1}\mathbf 1\): the same derivation with a matrix.)
- Combine two unbiased, independent estimates with variances \(v_1, v_2\)? (The same problem: weight each by
  \(1/v_i\). The combined variance is \(1/(1/v_1 + 1/v_2)\).)
- What if some \(x_i\) has an upper limit? (Inequality constraints: KKT conditions. See the capped-allocation problem.)
- Maximise \(\mu^\top w - \tfrac{\gamma}{2} w^\top \Sigma w\) with no constraint? (\(w = \tfrac1\gamma \Sigma^{-1}\mu\).)
