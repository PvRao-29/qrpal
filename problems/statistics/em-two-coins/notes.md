### The idea
Two easy problems are tangled together. If you knew which coin each session used, estimating the coins
would be trivial: heads over flips, coin by coin. If you knew the coins, guessing which one a session used
would be a one-line application of Bayes' rule. EM alternates between the two: guess the hidden labels
*softly* (E-step), then re-estimate as if those soft labels were data (M-step). Each round provably cannot
lower the likelihood of what you actually observed.

### Derivation
**E-step.** For a session with \(h\) heads in \(n\) flips and prior \(w\) on coin A (here \(w = \tfrac12\)):

$$r = P(A \mid h) = \frac{w\,\theta_A^{h}(1-\theta_A)^{n-h}}{w\,\theta_A^{h}(1-\theta_A)^{n-h} + (1-w)\,\theta_B^{h}(1-\theta_B)^{n-h}} = \frac{1}{1 + e^{\ell_B - \ell_A}},$$

where \(\ell_c = \log(\text{prior}_c) + h\log\theta_c + (n-h)\log(1-\theta_c)\). The binomial coefficient is
the same for both coins and cancels. The last form is what you compute: a logistic function of a difference
of logs, which cannot underflow.

**M-step.** With the labels known, the log-likelihood of coin A's sessions would be
\(\sum_i [h_i\log\theta_A + (n_i - h_i)\log(1-\theta_A)]\). Replace "is A" by its expected value \(r_i\) and
maximise:

$$\theta_A = \frac{\sum_i r_i h_i}{\sum_i r_i n_i}, \qquad \theta_B = \frac{\sum_i (1-r_i) h_i}{\sum_i (1-r_i) n_i}, \qquad w = \frac1m\sum_i r_i \ \ (\text{if } w \text{ is estimated}).$$

**Why the likelihood cannot fall.** For any weights \(r_i\), Jensen's inequality gives a lower bound on the
log-likelihood, \(\ell(\theta) \ge \sum_i \big[r_i\log\frac{P(h_i, A \mid \theta)}{r_i} + (1-r_i)\log\frac{P(h_i, B \mid \theta)}{1-r_i}\big]\),
with equality when \(r_i\) is the posterior at \(\theta\). The E-step makes the bound touch \(\ell\) at the
current \(\theta\); the M-step maximises the bound. So \(\ell(\theta_{\text{new}}) \ge \text{bound}(\theta_{\text{new}}) \ge \text{bound}(\theta_{\text{old}}) = \ell(\theta_{\text{old}})\).

### Sanity checks
- Five sessions of ten flips with 5, 9, 8, 4, 7 heads, from \((0.6, 0.5)\): one iteration gives
  \((0.713, 0.581)\), ten give \((0.797, 0.520)\), and the log-likelihood climbs \(-11.32 \to -10.09 \to -9.797\).
- Start with \(\theta_A = \theta_B\) and every \(r_i\) is \(\tfrac12\): both coins jump to the pooled frequency
  (0.66) and stay there forever. It is a stationary point but not a maximum (log-likelihood \(-10.28\)); a
  start of \((0.501, 0.499)\) escapes it and reaches the same \((0.797, 0.520)\).
- With thousands of flips per session every \(r_i\) is 0 or 1 to machine precision, and EM becomes "assign
  each session to the nearer coin, then average": k-means in one dimension. It converges in a step or two.
- Swap the starting values and the answer comes back swapped. The likelihood cannot tell the labels apart.

### Usual mistakes
- Multiplying out \(\theta^h(1-\theta)^{n-h}\) with \(n\) in the thousands: \(0/0\).
- Computing the log-odds carefully and then using \(1 - r_i\) for coin B. When coin A explains every session far
  better, every \(r_i\) rounds to 1 and coin B's update becomes \(0/0\), although it is a well-defined ratio of
  tiny weights. Keep \(\log r_i\) and \(\log(1 - r_i)\) separately and rescale each coin's weights by its own
  largest one before the M-step.
- Hard assignment (give each session wholly to the likelier coin). That is a different algorithm and gives
  different numbers whenever sessions are short.
- Updating \(\theta_A\) and then using the new value in the responsibilities for \(\theta_B\). Both updates
  use the E-step's responsibilities.
- Averaging per-session head fractions instead of dividing weighted heads by weighted flips; the two differ
  when sessions have different lengths.
- Dropping \(\binom{n}{h}\) from the log-likelihood because it "cancels". It cancels in \(r\), not in \(\ell\).

### What it does not guarantee, and where you will meet it again
EM climbs to a stationary point of the likelihood, which may be a local maximum or the symmetric saddle
above; which one depends on the start. Run it from several starts and keep the highest likelihood. It also
converges only linearly, and slowly when the two coins are similar (little information about the labels).

The same two steps fit any model with a hidden label. Replace "coin" by "volatility regime" and the binomial
by a normal density and you have a Gaussian mixture for returns; let the label depend on yesterday's label
and you have a hidden Markov model, whose E-step is the forward-backward recursion. In each case the E-step
outputs regime probabilities and the M-step computes probability-weighted means, variances and frequencies.

### Follow-ups an interviewer asks next
- *How do you pick the number of components?* Not by likelihood, which always rises with more components.
  Use held-out likelihood or a penalised criterion such as BIC.
- *What if the M-step has no closed form?* Any step that raises the bound is enough (generalised EM): one
  gradient or Newton step.
- *Standard errors for the estimates?* From the curvature of the observed-data log-likelihood at the optimum
  (not of the bound), or a bootstrap over sessions.
- *Why is it slow when the coins are close?* The convergence rate is the share of information that is
  missing; when sessions barely identify their coin, that share is near one.
