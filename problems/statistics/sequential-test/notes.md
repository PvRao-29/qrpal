### The idea
Each flip adds one of two fixed numbers to the log-likelihood ratio, so \(S_n = \log\Lambda_n\) is a random
walk. Under \(H_0\) it drifts down, under \(H_1\) it drifts up. The test is "walk until you leave the interval
\((b, a)\)", and every question about it (error rates, expected duration) is a question about a random walk
between two barriers, answered with the same two martingales as gambler's ruin.

### Derivation
**The walk.** A head adds \(u = \log(p_1/p_0) > 0\), a tail adds \(d = \log\frac{1-p_1}{1-p_0} < 0\). Its drift
per flip is \(E[z] = pu + (1-p)d\), which is negative at \(p = p_0\) and positive at \(p = p_1\) (these are minus
and plus a Kullback-Leibler divergence).

**The thresholds.** Every sequence that stops at the top has \(\Lambda \ge A\), i.e. it is at least \(A\) times
more likely under \(H_1\) than under \(H_0\). Summing over those sequences,
\(P_1(\text{top}) \ge A\,P_0(\text{top})\), that is \(1 - \beta \ge A\alpha\). The same argument at the bottom gives
\(\beta \le B(1 - \alpha)\). Taking equality gives \(A = (1-\beta)/\alpha\) and \(B = \beta/(1-\alpha)\). Nothing in
this argument cares how many times you looked: the guarantee is about where the walk stops, which is why
peeking is allowed.

**Expected duration.** Ignore the overshoot, so \(S_N\) is \(a\) or \(b\). Choose \(h \ne 0\) with
\(E[e^{hz}] = 1\); then \(e^{hS_n}\) is a martingale and optional stopping gives
\(\pi e^{ha} + (1-\pi)e^{hb} = 1\):

$$\pi = P(\text{stop at the top}) = \frac{1 - e^{hb}}{e^{ha} - e^{hb}}, \qquad E[N] = \frac{\pi a + (1 - \pi)\,b}{E[z]},$$

the second by Wald's identity \(E[S_N] = E[N]\,E[z]\). At \(p = p_0\), \(h = 1\) (because \(E_0[\Lambda] = 1\)) and
\(\pi = \alpha\); at \(p = p_1\), \(h = -1\) and \(\pi = 1 - \beta\). Otherwise solve for \(h\) by bisection:
\(g(h) = E[e^{hz}] - 1\) is convex with \(g(0) = 0\) and slope \(E[z]\) there, so its other root lies on the side
where \(g\) first dips below zero.

### Sanity checks
- \(p_0 = 0.5\), \(p_1 = 0.6\), \(\alpha = \beta = 0.05\): about 130 flips expected under either hypothesis. A
  fixed-sample test with the same error rates needs 268. Sequential testing roughly halves the data.
- It is slowest when the truth is in between: 213 flips at \(p \approx 0.55\), where the drift vanishes. And
  \(N\) is random: an individual run can take far longer than its mean.
- \(p_0 = \tfrac13\), \(p_1 = \tfrac23\), \(\alpha = \beta = \tfrac19\): the steps are \(\pm\log 2\) and the barriers
  sit exactly three steps away, so this *is* gambler's ruin on \(\{0, \dots, 6\}\) from 3. The formula gives
  exactly 7 flips at \(p = \tfrac13\), with no approximation.
- **How good is the approximation?** It ignores overshoot, so it runs a little low. Exact values for the
  first design are 135.2 and 136.6 flips against Wald's 129.8 and 131.6 (4% low), and 226 against 213 in
  the middle. With big steps it is worse: for 0.5 against 0.75, 18.4 against an exact 20.8 (11% low). In
  that first design the overshoot also leaves the realised error rates slightly *better* than nominal (4.6%
  each); in general only \(\alpha' \le \alpha/(1-\beta)\) and \(\beta' \le \beta/(1-\alpha)\) are guaranteed.

### Why peeking breaks a fixed-sample test
A z-test at 1.96 has a 5% false-positive rate if you look once. Look five times at equal intervals and stop
at the first "significant" result, and the rate is 14%; ten looks, 19%; a hundred, 37%. With unlimited
looks it tends to 100%, because a driftless walk eventually exceeds any multiple of \(\sqrt n\). The SPRT
fixes the boundary in advance, in likelihood-ratio space, so the total probability of ever crossing the
wrong barrier is bounded once and for all.

### Usual mistakes
- Using \(1/\alpha\) and \(\beta\) for the thresholds, or putting them the wrong way up.
- Evaluating the ratio only after the last flip. The decision is made at the *first* crossing.
- Multiplying thousands of ratios instead of adding logs.
- Plugging \(\alpha\) and \(\beta\) into the duration formula when the truth is neither \(p_0\) nor \(p_1\).
- Taking the root \(h = 0\), which always solves \(E[e^{hz}] = 1\) and says nothing.

### Follow-ups an interviewer asks next
- *Expected duration when the drift is zero?* Use the martingale \(S_n^2 - nE[z^2]\):
  \(E[N] \approx -ab/E[z^2]\), the analogue of \(i(N - i)\) for a fair walk.
- *A live strategy with normal daily P&L, \(H_0\): mean 0 against \(H_1\): mean \(\mu_1\)?* The increment is
  \(\frac{\mu_1}{\sigma^2}\big(x - \frac{\mu_1}{2}\big)\), so the barriers are two parallel lines on the cumulative
  P&L chart: a stop-loss and a "promote" line, each rising at \(\mu_1/2\) per day.
- *Is the SPRT optimal?* Yes, among all tests with the same two error rates it has the smallest expected
  sample size under both \(H_0\) and \(H_1\) (Wald-Wolfowitz). Not in between, hence truncated and
  group-sequential designs.
- *You must decide by a deadline.* Truncate: stop at \(n_{\max}\) and decide by the sign of \(S\) relative to a
  cut-off; the error rates rise slightly and can be recomputed exactly by propagating the walk.
