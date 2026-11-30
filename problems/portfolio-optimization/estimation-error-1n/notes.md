### The idea
The plug-in position is linear in the estimated means and the utility is quadratic in the position, so the
expected utility only needs the first two moments of \(\hat\mu\). The noise in \(\hat\mu\) enters through
\(E[\hat\mu^\top\Sigma^{-1}\hat\mu]\), and the trace of \(\Sigma^{-1}\cdot\Sigma/T\) is \(N/T\) whatever \(\Sigma\) is: every
asset you add costs the same, and nothing about the assets helps.

### Derivation
With \(\theta^2 = \mu^\top\Sigma^{-1}\mu\) (the squared maximum Sharpe ratio):
\(U(\hat w) = \tfrac1\gamma\mu^\top\Sigma^{-1}\hat\mu - \tfrac1{2\gamma}\hat\mu^\top\Sigma^{-1}\hat\mu\), and
\(E[\hat\mu^\top A\hat\mu] = \mu^\top A\mu + \operatorname{tr}(A\Sigma)/T\), so

$$E[U(\hat w)] = \frac{\theta^2 - N/T}{2\gamma}, \qquad U^* - E[U(\hat w)] = \frac{N}{2\gamma T}.$$

1/N, optimally scaled: \(\max_c\, c\,\mathbf 1^\top\mu - \tfrac\gamma2 c^2\mathbf 1^\top\Sigma\mathbf 1 = \theta_e^2/(2\gamma)\),
\(\theta_e^2 = (\mathbf 1^\top\mu)^2/\mathbf 1^\top\Sigma\mathbf 1\). The plug-in wins iff \(T > N/(\theta^2 - \theta_e^2)\).
Writing \(\mu = c\Sigma\mathbf 1 + r\) with \(c = \mathbf 1^\top\mu/\mathbf 1^\top\Sigma\mathbf 1\) (so \(\mathbf 1^\top r = 0\)) gives
\(\theta^2 - \theta_e^2 = r^\top\Sigma^{-1}r\) with no cancellation.

Shrinking: \(E[U(k\hat w)] = \tfrac1\gamma\big(k\theta^2 - \tfrac{k^2}{2}(\theta^2 + N/T)\big)\), maximised at
\(k^* = \theta^2/(\theta^2 + N/T)\) with value \(\theta^4/\big(2\gamma(\theta^2 + N/T)\big)\), always positive.

### Sanity checks
- \(T \to \infty\): no loss. \(\mu = 0\): the plug-in loses \(N/(2\gamma T)\), pure noise trading.
- \(N = 1\): 1/N is the asset; the plug-in can only lose.
- The example: monthly Sharpe ratios 0.2 and 0.125 give \(\theta^2 - \theta_e^2 \approx 0.00075\), so about 2,700
  months of data before estimation pays. Expected returns are that hard to estimate.
- \(E[U(\hat w)]\) is negative when \(T < N/\theta^2\): you would do better holding cash.

### Usual mistakes
- Forgetting the trace term: \(E[\hat\mu^\top A\hat\mu] \ne \mu^\top A\mu\).
- Comparing with unscaled 1/N (fully invested, any leverage) and concluding something about the direction when
  the difference is really about leverage.
- Computing \(\theta^2 - \theta_e^2\) as a difference of two nearly equal numbers.
- Thinking more assets help the plug-in: the gap \(\theta^2 - \theta_e^2\) must grow faster than \(N\) for that.

### Follow-ups an interviewer asks next
- *What if \(\Sigma\) is estimated too?* The position becomes \(\hat\Sigma^{-1}\hat\mu/\gamma\); with Wishart moments
  the loss is larger, and the expected utility involves factors like \(T/(T - N - 2)\). Shrinking helps even more.
- *Is \(k^*\) usable?* It needs \(\theta^2\). Estimate it by \(\hat\theta^2 - N/T\) (unbiased), which gives a
  James–Stein-type rule; scaling by \(1 - N/(T\hat\theta^2)\), clipped at zero.
- *Can you combine the plug-in with 1/N?* Yes: the best mix of the two beats both (in expectation, with the mix
  weight known), and it is derived by the same moment calculation.
- *What does this say about backtests of optimised portfolios?* In-sample the plug-in's utility is
  \((\hat\theta^2)/(2\gamma)\), biased up by \(N/(2\gamma T)\) on average: the in-sample and out-of-sample gaps are
  equal and opposite.
