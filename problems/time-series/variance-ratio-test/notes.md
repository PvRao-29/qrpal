### The idea
Under a random walk, returns are uncorrelated, so the variance of a \(k\)-period sum is \(k\) times the one-period
variance and \(\mathrm{VR}(k) = 1\). Autocorrelation adds (or removes) the off-diagonal covariances, exactly as in
"Autocorrelation and the Root-Time Rule": \(\mathrm{VR} > 1\) is momentum, \(\mathrm{VR} < 1\) is mean reversion. The
estimator uses every overlapping window for power, and two corrections so that both variances are unbiased
under the null. The window sums are differences of one prefix sum, so the whole thing is \(O(T)\).

### Derivation
**Bias corrections.** Under i.i.d. returns with variance \(\sigma^2\), \(T - 1\) makes \(\hat\sigma^2_a\) unbiased. A
window sum \(W\) minus \(k\hat\mu\) has variance
\(k\sigma^2 - 2k\cdot k\sigma^2/T + k^2\sigma^2/T = k\sigma^2(1 - k/T)\), because \(\hat\mu\) overlaps the window.
There are \(T - k + 1\) windows, so dividing by \(m = k(T-k+1)(1 - k/T)\) makes \(\hat\sigma^2_c\) unbiased too.

**Link to autocorrelations.** Expanding the window variances,
$$\mathrm{VR}(k) \approx 1 + 2\sum_{j=1}^{k-1}\Big(1 - \frac{j}{k}\Big)\hat\rho_j ,$$
the sample version of the autocorrelation problem's formula (on 200,000 AR(1) returns the two agree to three
decimals).

**z-statistic.** Under the null the \(\sqrt T\,\hat\rho_j\) are approximately independent \(N(0,1)\), so
$$\mathrm{Var}(\mathrm{VR} - 1) \approx \frac{4}{T}\sum_{j=1}^{k-1}\Big(1 - \frac jk\Big)^2 = \frac{2(2k-1)(k-1)}{3kT}.$$
For \(k = 2\) this is \(1/T\): \(z \approx \sqrt T\,\hat\rho_1\), the familiar \(1/\sqrt n\) rule.

**Prefix sums.** With \(c_t = \sum_{i \le t}(r_i - \hat\mu)\), the window ending at \(t\) is \(c_t - c_{t-k}\).

### Sanity checks
- `[1, -1, 1, -1]`: every 2-period sum is 0, \(\mathrm{VR} = 0\), \(z = -2\). `[1, 1, 2, 2]`: \(\mathrm{VR} = 2\).
- Simulated i.i.d. returns (\(T = 1000\), \(k = 2, 5, 10\)): \(z\) has mean 0, variance 0.99 to 1.02, and
  \(|z| > 1.96\) about 5% of the time.
- **Volatility clustering breaks the homoskedastic \(z\).** On uncorrelated GARCH returns
  (\(\alpha = 0.1\), \(\beta = 0.88\)) the variance of \(z\) is about 1.6 and the 5% test rejects 10 to 13% of the
  time. Real returns cluster, so use the heteroskedasticity-robust version, which weights each lag's variance by
  a fourth-moment estimate.

### Usual mistakes
- Non-overlapping windows: valid, but it throws away most of the data and has a different variance.
- Dropping the corrections (divisors \(T\) and \(k(T-k+1)\)): biased downward when \(k/T\) is not small.
- Summing each window from scratch: \(O(Tk)\).
- Reading \(z\) from a single \(k\) after trying many: the tests at different \(k\) are strongly correlated, so
  "the best \(k\)" overstates significance.

### Follow-ups an interviewer asks next
- What does \(\mathrm{VR}(k) = 1.3\) at \(k = 5\) on daily returns mean for risk? (Weekly variance is 30% above
  \(5\times\) daily, so true weekly volatility is \(\sqrt{1.3} \approx 1.14\) times what \(\sqrt5\) scaling says.)
- What produces \(\mathrm{VR} < 1\) without any alpha? (Bid-ask bounce and price discreteness: negative lag-1
  autocorrelation from trade prices hopping between bid and ask.)
- Why log returns? (They add over time, so the \(k\)-period return is exactly the window sum.)
- How do you test several horizons at once? (A joint test on the maximum \(|z(k)|\) across \(k\), such as
  Chow-Denning, with critical values adjusted for the number of horizons.)
