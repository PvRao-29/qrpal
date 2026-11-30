### The idea
\(J\) is a quadratic in the unknown holdings, and each \(x_k\) appears in only three places: the trade into it,
the trade out of it, and its own risk term. So the first-order condition for \(x_k\) involves only \(x_{k-1}\),
\(x_k\) and \(x_{k+1}\). That is a linear second-order difference equation with constant coefficients, and those
are solved by exponentials. The two boundary values \(x_0 = X\), \(x_N = 0\) pick the combination.

### Derivation
Differentiate \(J = \sum_k \eta\,(x_{k-1} - x_k)^2 + \lambda\sigma^2 x_k^2\) with respect to \(x_k\),
\(1 \le k \le N-1\):

$$-2\eta\,(x_{k-1} - x_k) + 2\eta\,(x_k - x_{k+1}) + 2\lambda\sigma^2 x_k = 0
\quad\Longrightarrow\quad x_{k+1} - 2x_k + x_{k-1} = c\,x_k, \qquad c = \frac{\lambda\sigma^2}{\eta}.$$

The left side is the discrete second derivative: the schedule curves in proportion to the holdings.

Try \(x_k = r^k\). Then \(r + 1/r = 2 + c\). The two roots multiply to 1, so write them \(e^{\pm\kappa}\):

$$2\cosh\kappa = 2 + c \quad\Longleftrightarrow\quad 2\sinh\frac{\kappa}{2} = \sqrt{c}
\quad\Longleftrightarrow\quad \kappa = 2\,\operatorname{asinh}\frac{\sqrt c}{2}.$$

The general solution is \(A e^{\kappa k} + B e^{-\kappa k}\). The combination that vanishes at \(k = N\) is
\(\sinh(\kappa(N - k))\), and scaling it to \(X\) at \(k = 0\) gives

$$x_k = X\,\frac{\sinh\big(\kappa\,(N - k)\big)}{\sinh(\kappa N)}, \qquad
n_k = x_{k-1} - x_k = X\,\frac{2\sinh(\kappa/2)\,\cosh\big(\kappa\,(N - k + \tfrac12)\big)}{\sinh(\kappa N)}.$$

\(J\) is strictly convex (a sum of squares with \(\eta > 0\)), so this stationary point is the minimum. The
trades \(n_k\) shrink with \(k\): the sale is **front-loaded**. With \(c = 0\) the second difference is zero and
the schedule is the straight line \(X(1 - k/N)\): equal slices, TWAP.

### Discrete is not continuous
In continuous time the same argument gives \(x'' = c\,x\) and the rate \(\sqrt c\). Here the rate is
\(\kappa = 2\operatorname{asinh}(\sqrt c/2)\), which is smaller: \(0.962\) against 1 at \(c = 1\). They agree
only as \(c \to 0\), that is, when a period is short compared with the time scale of the sale. With two
periods and \(c = \tfrac12\) the exact answer is \(x_1 = 0.4X\); the continuous-time rate gives \(0.3966X\).

### Numerics
\(\sinh(\kappa N)\) overflows a double once \(\kappa N\) passes about 710. Divide through by \(e^{\kappa N}\)
and only decaying exponentials are left:

$$\frac{\sinh(\kappa(N-k))}{\sinh(\kappa N)} = e^{-\kappa k}\;\frac{1 - e^{-2\kappa(N-k)}}{1 - e^{-2\kappa N}}.$$

Marching the recurrence forward, \(x_{k+1} = (2 + c)\,x_k - x_{k-1}\), is tempting and wrong for long
schedules: the solution you want decays like \(e^{-\kappa k}\), and rounding error excites the other root,
which grows like \(e^{+\kappa k}\). Solving the tridiagonal system directly (forward elimination, back
substitution) is stable and \(O(N)\), and is a good way to check the closed form.

### Sanity checks
- \(N = 2\): minimise \(\eta[(X - x)^2 + x^2] + \lambda\sigma^2 x^2\) to get \(x_1 = X/(2 + c)\). With
  \(c = \tfrac12\), \(x_1 = 0.4X\).
- \(c = \tfrac12\) makes \(e^{\kappa} = 2\): on a long schedule you sell half of what is left each period.
- Multiply the first-order condition by \(x_k\) and sum: at the optimum \(J^* = \eta\,X\,n_1\). In the
  two-period example, \(0.1 \times 1000 \times 600 = 60000\).
- Equal slices have the least impact of any schedule, \(\eta X^2/N\) (Cauchy-Schwarz). The optimum pays more
  impact to carry less variance: 52000 and 160000 against 50000 and 250000.

### Usual mistakes
- Using \(\kappa = \sqrt c\).
- Charging risk on the holdings before each trade. That adds the constant \(\lambda\sigma^2X^2\): the same
  schedule, a different variance.
- Returning the trades, or \(N\) numbers instead of \(N + 1\).
- A sign slip that back-loads the sale. More risk aversion must mean selling sooner.

### Follow-ups an interviewer asks next
- **What sets the time scale?** \(1/\kappa\) periods. On a long horizon \(x_k \approx X e^{-\kappa k}\) and the
  deadline stops mattering. In continuous time \(1/\kappa = \sqrt{\eta/(\lambda\sigma^2)}\), the same
  \(\sqrt{a/b}\) as in "How Fast to Trade", with the price of risk standing in for alpha decay.
- **What is the efficient frontier?** Each \(\lambda\) gives one (variance, impact) pair. Sweeping \(\lambda\)
  traces a convex curve whose slope is \(-\lambda\); TWAP is its minimum-cost end.
- **Permanent impact?** If each share sold lowers all later prices by \(g\), the extra cost is
  \(\tfrac12 g\,(X^2 - \sum n_k^2)\): a constant, and an \(\eta\) smaller by \(g/2\). The shape is
  unchanged.
- **Should the schedule react to the price?** Not here: a driftless random walk gives past moves no
  information about future ones. Add alpha, or a risk limit on realised P&L, and it becomes adaptive.
