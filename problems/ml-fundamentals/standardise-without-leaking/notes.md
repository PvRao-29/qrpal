### The idea
A scaler has two separate steps: **fit** (learn a mean and an sd) and **transform** (apply them). Leakage is any
path by which rows the model will be judged on take part in a fit step. Keep the two steps apart and the rule
enforces itself: fit on training rows, transform everything.

### Derivation
For column \(j\) with training values \(x_1, \dots, x_n\):

$$m = \frac1n \sum_i x_i, \qquad s = \sqrt{\frac{1}{n-1} \sum_i (x_i - m)^2}, \qquad z = \frac{x - m}{s}.$$

**Size of the leak for one test row.** Let \(d = (x - m)/s\) be the clean z-score of a test value \(x\). Pooling it
with the \(n\) training rows moves the mean to \(m + (x - m)/(n+1)\) and changes the sum of squares to
\((n-1)s^2 + \tfrac{n}{n+1}(x - m)^2\). Dividing,

$$z_{\text{leaky}} = \frac{d \cdot \frac{n}{n+1}}{\sqrt{\frac{n-1}{n} + \frac{d^2}{n+1}}} .$$

The ratio \(z_{\text{leaky}} / d\) is at most \(\sqrt{n^3 / ((n+1)^2 (n-1))} < 1\): the leaky score has the same sign
and is always **closer to zero**. The test row is made to look more like the training data than it is.

### Sanity checks
- \(d = 0\): no gap. A row at the training mean changes nothing but the count.
- \(d \to \infty\): \(z_{\text{leaky}} \to n/\sqrt{n+1}\). With \(N\) pooled rows no z-score can exceed
  \((N-1)/\sqrt N\), however extreme the value. In the example \(N = 4\): the cap is 1.5 and the leaky score is 1.47,
  for a point 8 sds out.
- For a typical row (\(|d| \approx 1\)) and large \(n\) the gap is of order \(1/n\). The leak bites with short
  windows, outliers and regime changes, which are the cases you most need to see.

### Usual mistakes
- Dividing by \(n\) instead of \(n - 1\), or dividing by a zero sd.
- Standardising the test set with its **own** mean and sd. The model's coefficients are in training units; this
  also erases any shift between the two periods.
- Fitting the scaler once, before cross-validation. Each fold must re-fit it on that fold's training rows.
- Thinking the leak is harmless because it is small here. The same mistake with a statistic that involves the
  target (selecting features by their correlation with \(y\) on all rows) manufactures skill out of noise.

### Follow-ups an interviewer asks next
- What replaces "the training rows" in a time series? (A trailing or expanding window, or an exponentially
  weighted mean and variance, ending strictly before the row being scaled.)
- Is ranking each stock's signal against the other stocks on the same day a leak? (No: it uses only values
  known at that time, provided the list of stocks is the one you had then.)
- What else must be fitted on training rows only? (Winsorising limits, imputed means, principal-component
  loadings, feature selection, the hyperparameters themselves.)
- Why standardise at all? (Penalties, distances and gradient steps all depend on the units of each column.)
