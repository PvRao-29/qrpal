### The idea
Factor out the largest exponential. With \(m = \max_i x_i\),

$$\ln \sum_i e^{x_i} = m + \ln \sum_i e^{x_i - m}.$$

Every shifted exponent is \(\le 0\), so nothing overflows, and one term is exactly \(e^0 = 1\), so the sum is at
least 1 and its logarithm is safe. Terms that underflow after the shift are smaller than \(e^{-745}\) relative to a
sum of at least 1: losing them changes nothing at double precision.

### Derivation
**logsumexp.** \(\sum_i e^{x_i} = e^m \sum_i e^{x_i - m}\); take logs. The sum lies in \([1, n]\).

**softmax.** The same factor \(e^m\) cancels between numerator and denominator:
\(\text{softmax}(x)_i = e^{x_i - m} / \sum_j e^{x_j - m}\). Compute the shifted exponentials once and divide. The
alternative \(e^{x_i - \text{logsumexp}(x)}\) is equal on paper but feeds the rounding error of a number of size
\(|m|\) into the exponent, which costs digits in every probability when \(|x|\) is large.

**log_sub_exp.** With \(d = b - a < 0\), \(\ln(e^a - e^b) = a + \ln(1 - e^d)\). Two regimes:
- \(d\) near 0: \(1 - e^d\) is a cancellation. Write it as \(-\text{expm1}(d)\), which is accurate.
- \(d \ll 0\): \(1 - e^d\) is close to 1 and its log is tiny; `log(1 - e^d)` rounds \(1 - e^d\) to 1 first. Use
  \(\text{log1p}(-e^d)\).

Switching at \(d = -\ln 2\) (where \(e^d = \tfrac12\)) keeps both branches accurate.

### Sanity checks
- \(n\) equal entries \(x\): \(x + \ln n\). One entry far above the rest: about that entry.
- \(\text{logsumexp} \ge \max_i x_i\) and \(\le \max_i x_i + \ln n\): a bound worth quoting.
- The softmax is unchanged by adding a constant to every score; logsumexp shifts by that constant.
- \(\ln(1 - e^{-40}) \approx -4.25 \times 10^{-18}\): `log(1 - exp(-40))` returns exactly 0.

### Usual mistakes
- Shifting by the first element or by the mean instead of the maximum: a later, larger term can still overflow.
- Shifting by the minimum: every term then overflows for spread-out inputs.
- Dropping the \(+m\) at the end, or adding \(\ln n\) out of habit.
- Using `exp(x - logsumexp(x))` for the softmax and wondering why tiny probabilities are off in the eleventh digit.
- In `log_sub_exp`, a single formula for every gap: one regime is always broken.

### Follow-ups an interviewer asks next
- Why does a mixture model's EM need this? (The E-step's responsibilities are a softmax of
  \(\ln w_k + \ln f_k(x)\); for long samples the log-likelihoods are in the thousands.)
- A streaming version? (Keep a running maximum \(m\) and \(s = \sum e^{x_i - m}\); when a new maximum arrives,
  rescale \(s \leftarrow s\,e^{m_{\text{old}} - m_{\text{new}}} + 1\).)
- What is the gradient of logsumexp? (The softmax: that is why the two always appear together.)
- Logistic loss \(\ln(1 + e^z)\) for large \(z\)? (It is \(\text{logsumexp}(0, z)\): \(z + \text{log1p}(e^{-z})\)
  for \(z > 0\), `log1p(exp(z))` otherwise.)
