### The idea
The log of a geometric average is an average of correlated normals, hence normal, so the geometric Asian is a
Black–Scholes-type formula with an adjusted forward and variance. The arithmetic average is always at least the
geometric one and, for moderate vol, almost perfectly correlated with it path by path. That is what a control
variate needs: a quantity you can simulate on the same paths, whose mean you know exactly.

### Derivation
\(\ln S_{t_i} = \ln S + \nu t_i + \sigma W_{t_i}\) with \(\nu = r - q - \tfrac12\sigma^2\). Then
\(E[\ln G] = \ln S + \nu\frac{T(n+1)}{2n}\) and, since \(\operatorname{Cov}(W_{t_i}, W_{t_j}) = \min(t_i, t_j)\),

$$\operatorname{Var}[\ln G] = \frac{\sigma^2}{n^2}\sum_{i,j}\min(t_i, t_j) = \frac{\sigma^2T(n+1)(2n+1)}{6n^2}.$$

So the geometric call is \(e^{-rT}\big[e^{\mu + v/2}\Phi(d_1) - K\Phi(d_2)\big]\). Control variate: for any \(\beta\),
\(\bar Y - \beta(\bar G - G^*)\) is unbiased (for fixed \(\beta\)), with variance \(\operatorname{Var}(Y) - 2\beta\operatorname{Cov}(Y, G) + \beta^2\operatorname{Var}(G)\),
minimised at \(\beta^* = \operatorname{Cov}/\operatorname{Var}(G)\), where it equals \((1 - \rho^2)\operatorname{Var}(Y)\).

### Sanity checks
- \(n = 1\): the geometric Asian is the vanilla call, 10.45 for the textbook case.
- Averaging lowers the effective vol to about \(\sigma/\sqrt3\) for many fixings, so the Asian is much cheaper than the
  vanilla (5.94 with monthly fixings).
- With monthly fixings at 20% vol the two payoffs have a correlation above 0.999, and the standard error falls by
  a factor of about 35 (\(1/\sqrt{1 - \rho^2}\)): the accuracy of more than a thousand times as many plain paths.

### Usual mistakes
- Including \(t_0\) as a fixing, or using the continuous-average variance \(\sigma^2T/3\) for a few fixings.
- Estimating \(\beta\) and then evaluating on the same tiny sample: a small bias of order \(1/M\) (negligible here, but
  you should know it exists).
- Using \(\bar G - G^*\) with \(G^*\) priced at a different number of fixings than the simulated control.

### Follow-ups an interviewer asks next
- *Other control variates?* The underlying itself (mean known), or the vanilla call; the geometric Asian wins
  because its correlation with the target is highest.
- *Antithetic variates?* Use \(Z\) and \(-Z\); they help for monotone payoffs and combine with the control.
- *Why does a fixed-strike Asian have lower vega than a vanilla?* Early fixings have already been "used up"
  by the time vol matters; the average's variance is about a third of the terminal variance.
