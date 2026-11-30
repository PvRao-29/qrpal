### The idea
A distribution is a row vector, and one step of the chain multiplies it by \(P\) on the right. Everything about
\(n\) steps is a matrix power, but you rarely need the whole power: one row of \(P^n\) is the start vector pushed
forward \(n\) times. With two states there is only one way to be out of equilibrium, so \(P^n\) has a closed form.

### Derivation
**One step.** Condition on where the chain is now: \(\mu_{n+1}(t) = \sum_s \mu_n(s) P_{st}\), so \(\mu_{n+1} = \mu_n P\)
and \(\mu_n = \mu_0 P^n\). Then \((P^n)_{ij}\) is entry \(j\) of \(e_i P^n\): \(n\) vector steps at \(m^2\) each,
instead of \(n\) matrix products at \(m^3\) each.

**Two states.** Let \(x_n = P(X_n = 0)\) and \(\lambda = 1 - a - b\). Then
\(x_{n+1} = (1 - a)x_n + b(1 - x_n) = b + \lambda x_n\), whose fixed point is \(\pi_0 = b/(a+b)\). Subtracting,
\(x_{n+1} - \pi_0 = \lambda (x_n - \pi_0)\), so \(x_n = \pi_0 + \lambda^n (x_0 - \pi_0)\). Start in 0 (\(x_0 = 1\)) and in
1 (\(x_0 = 0\)):

$$P^n = \frac{1}{a+b}\begin{pmatrix} b & a \\ b & a \end{pmatrix} + \frac{\lambda^n}{a+b}\begin{pmatrix} a & -a \\ -b & b \end{pmatrix}, \qquad a + b > 0 .$$

This is the eigen-decomposition of \(P\): eigenvalue 1 carries the stationary rows, and the other eigenvalue is
\(\operatorname{tr} P - 1 = 1 - a - b\).

### Sanity checks
- \(n = 0\) gives \(I\) and \(n = 1\) gives \(P\).
- \(a + b = 1\): \(\lambda = 0\), the next state ignores the current one, and every row equals \(\pi\) after one step.
- Weather chain: \(\lambda = 0.4\), so after five days the forecast is within \(0.4^5 \approx 1\%\) of the climate.
- \(a + b = 8 \times 10^{-10}\) at \(n = 10^9\): \(\lambda^n \approx e^{-0.8} \approx 0.45\). What matters is \(n(a+b)\), not \(n\).

### Usual mistakes
- Computing \(P\mu\) instead of \(\mu P\). A column vector times \(P\) averages a function; it does not move a distribution.
- Multiplying whole matrices to get one entry.
- Replacing \(P^n\) by its limit "because \(n\) is large".
- Dividing by \(a + b = 0\), or missing that \(a = b = 1\) never settles.

### Follow-ups an interviewer asks next
- Huge \(n\) for an \(m\)-state chain? (Repeated squaring: \(P^n\) in \(O(m^3 \log n)\).)
- What is \(P f\) for a column vector \(f\)? (\((Pf)_i = E[f(X_1) \mid X_0 = i]\): one-step expected values.)
- How fast does a bigger chain forget its start? (Roughly like \(|\lambda_2|^n\), the second-largest eigenvalue modulus.)
- What if \(a = b = 1\)? (\(P^n\) alternates, but the time average of \(P^k\) still tends to the rows \((\tfrac12, \tfrac12)\).)
