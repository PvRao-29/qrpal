### The idea
A recurrence with two lags is not a function of the last term alone, but it *is* a function of the last **pair**.
Stack the pair into a vector and one step becomes multiplication by a fixed \(2 \times 2\) matrix; \(n\) steps
become the \(n\)-th power of that matrix; and a power can be computed by repeated squaring, halving the exponent
each time. That is divide and conquer applied to the exponent.

### Derivation
$$\begin{pmatrix} a_n \\ a_{n-1} \end{pmatrix} = \begin{pmatrix} c_1 & c_2 \\ 1 & 0 \end{pmatrix} \begin{pmatrix} a_{n-1} \\ a_{n-2} \end{pmatrix} \quad\Longrightarrow\quad \begin{pmatrix} a_n \\ a_{n-1} \end{pmatrix} = M^{\,n-1} \begin{pmatrix} a_1 \\ a_0 \end{pmatrix}.$$

**Exponentiation by squaring.** Write the exponent in binary. Squaring repeatedly gives \(M, M^2, M^4, M^8, \dots\);
multiply together the ones whose bit is set:

```
result = I
while e > 0:
    if e is odd: result = result * base
    base = base * base
    e = e // 2
```

About \(\log_2 e\) squarings and at most as many extra products: roughly 120 matrix products for \(e = 10^{18}\)
instead of \(10^{18}\) steps. Reduce modulo `mod` after every product so the integers stay below \(\text{mod}^2\).

**Markov powers and the drift.** The same loop gives \(P^n\). But every product is rounded, so the rows of the
computed \(P^{2^j}\) sum to \(1 + \varepsilon\) with \(|\varepsilon| \sim 10^{-16}\), and squaring a matrix whose rows
sum to \(1 + \varepsilon\) gives rows summing to \((1 + \varepsilon)^2 \approx 1 + 2\varepsilon\). The error *doubles*
with each squaring: after 30 squarings (\(n \approx 10^9\)) it is about \(2^{30} \times 10^{-16} \approx 10^{-7}\).
In eigenvalue terms, the computed matrix has top eigenvalue \(1 + \varepsilon\) instead of 1, and
\((1 + \varepsilon)^n\) is not 1. The repair: **divide each row by its sum after every product**. That pins the top
eigenvalue at exactly 1. Errors along the other directions are damped, not amplified, because in an ergodic chain
every other eigenvalue has modulus below 1.

### Sanity checks
- Fibonacci: \(F_{10} = 55\), \(F_{90} = 2880067194370816120\), \(F_{10^{18}} \bmod (10^9 + 7) = 209783453\).
- \(c_1 = 2, c_2 = -1, a_0 = 0, a_1 = 1\) gives \(a_n = n\); \(c_2 = 0\) gives a geometric sequence \(a_1 c_1^{\,n-1}\).
- For \(P = \begin{pmatrix} 0.9 & 0.1 \\ 0.5 & 0.5 \end{pmatrix}\) the stationary distribution solves \(\pi P = \pi\):
  \(\pi = (5/6, 1/6)\), and every row of \(P^n\) converges to it at rate \(0.4^n\) (0.4 is the second eigenvalue).

### Usual mistakes
- Off by one in the exponent: \(M^{n-1}\) acts on \((a_1, a_0)\); \(M^n\) acts on \((a_1, a_0)\) to give
  \((a_{n+1}, a_n)\). Either works if you read the right component, and \(n = 0\) needs care in the first form.
- Reducing only at the end: the intermediate integers then have millions of digits.
- A negative result from a language whose `%` keeps the sign of the dividend (C, Java). Python's does not.
- Recursing on \(n\) with `power(n - 1)`, which is the linear loop again and overflows the stack.
- Trusting float matrix powers at huge \(n\) without checking the row sums.

### Follow-ups an interviewer asks next
- *Why is this the discrete version of solving a linear ODE?* \(x' = Ax\) has solution \(e^{At}x_0\); a linear
  recurrence \(x_{n} = Mx_{n-1}\) has solution \(M^n x_0\). In both, the eigenvalues of the matrix set the growth
  rates: \(a_n\) is a combination of \(\lambda_1^n\) and \(\lambda_2^n\), the roots of \(\lambda^2 = c_1\lambda + c_2\).
- *Closed form for Fibonacci?* Binet: \((\varphi^n - \psi^n)/\sqrt5\). In floats it is exact only up to \(n \approx 70\).
- *What does \(P^n\) converge to?* For an irreducible aperiodic chain, to a matrix whose rows all equal the
  stationary distribution; the second-largest eigenvalue modulus sets the speed (the mixing time).
- *A recurrence with \(k\) lags?* A \(k \times k\) companion matrix: \(O(k^3 \log n)\).
