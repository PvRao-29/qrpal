### The idea
Use Bayes in odds form: posterior odds = prior odds \(\times\) likelihood ratio. Because the tests are
independent given the true status, each result contributes its own ratio and they multiply. Only the *number*
of positives and negatives matters, not their order.

### Derivation
Let \(\pi\) be the prevalence, \(s\) the sensitivity, \(c\) the specificity. One result has likelihood ratio

$$LR_+ = \frac{s}{1-c} \ \ (\text{positive}), \qquad LR_- = \frac{1-s}{c} \ \ (\text{negative}).$$

After \(a\) positives and \(b\) negatives,

$$\text{odds} = \frac{\pi}{1-\pi}\, LR_+^{\,a}\, LR_-^{\,b}, \qquad P(\text{condition} \mid \text{results}) = \frac{\text{odds}}{1+\text{odds}}.$$

Example: \(\pi = 0.01\), \(s = c = 0.99\). Prior odds \(1:99\), \(LR_+ = 99\). One positive gives \(1:1\) (50%),
two give \(99:1\) (99%).

Follow-up: we need \(\frac{\pi}{1-\pi} LR_+^{\,k} \ge \frac{t}{1-t}\), so for \(LR_+ > 1\) and \(0 < \pi < t\)

$$k = \left\lceil \frac{\ln\frac{t}{1-t} - \ln\frac{\pi}{1-\pi}}{\ln LR_+} \right\rceil .$$

If \(\pi \ge t\) the answer is 0. If \(\pi = 0\) or \(LR_+ \le 1\) (that is, \(s \le 1 - c\)) positives never
raise the posterior: `None`.

### Sanity checks
- No results returns \(\pi\). When \(s = c\), one positive and one negative cancel exactly (\(LR_+ LR_- = 1\)).
- For a rare condition the posterior is roughly \(\pi \times LR_+\): \(0.01 \times 8 = 0.08\) against the exact \(8/107 \approx 0.075\).
- Count heads: of 10,000 people, 100 are sick. A 99% / 99% test flags 99 of them and 99 of the 9,900 healthy. Half the positives are false.

### Usual mistakes
- Reporting the sensitivity \(P(+ \mid \text{sick})\) when asked for \(P(\text{sick} \mid +)\).
- Taking the false-positive rate to be \(1 - s\). It is \(1 - c\).
- Multiplying probabilities instead of odds, or restarting the second test from the original prevalence.
- Follow-up: looping "until the posterior passes the target" when \(LR_+ \le 1\).

### Follow-ups an interviewer asks next
- For a rare condition, which matters more, sensitivity or specificity? (Specificity: \(LR_+ = s/(1-c)\) explodes as \(c \to 1\), while moving \(s\) anywhere between 0.5 and 1 changes it by at most a factor of two.)
- What if repeat tests on one person are correlated, say the same lab artefact? (The ratios no longer multiply; a perfectly correlated repeat adds nothing.)
- What does this look like in log-odds? (Additive: each positive adds \(\ln LR_+\). Stopping at a threshold is Wald's sequential probability ratio test.)
