### The idea
Nearest neighbours assumes one thing: similar inputs have similar outputs. The prediction is a local average, and
the single dial \(k\) sets how local. Small \(k\) follows the data closely (and its noise); large \(k\) averages the
noise away (and the signal with it). It is the cleanest picture of the bias-variance trade-off there is.

### Derivation
Sort the rows by distance to \(x_0\), ties by index, and average the first \(k\) targets:

$$\hat y(x_0) = \frac1k \sum_{i \in N_k(x_0)} y_i .$$

Suppose \(y_i = f(x_i) + \varepsilon_i\) with independent noise of variance \(\sigma^2\), and treat the training
inputs as fixed. The expected squared error for a new outcome at \(x_0\) splits into three parts:

$$E\big[(y_0 - \hat y(x_0))^2\big] = \underbrace{\sigma^2}_{\text{irreducible}}
+ \underbrace{\Big(f(x_0) - \frac1k \sum_{i \in N_k} f(x_i)\Big)^2}_{\text{bias}^2}
+ \underbrace{\frac{\sigma^2}{k}}_{\text{variance}} .$$

Variance falls like \(1/k\). Bias grows with \(k\), because the neighbours come from further away where \(f\) is
different.

**Effective parameters.** The fitted values at the training points are \(\hat y = S y\), where row \(i\) of \(S\)
has \(1/k\) in the columns of the \(k\) neighbours of \(x_i\). Each point is its own nearest neighbour, so every
diagonal entry is \(1/k\) and \(\operatorname{trace}(S) = n/k\): the fit spends about \(n/k\) degrees of freedom,
one per neighbourhood.

**Kernel.** \(\hat y(x_0) = \sum_i w_i y_i / \sum_i w_i\) with \(w_i = e^{-d_i^2/(2h^2)}\): the same local average
with soft edges. The bandwidth \(h\) does the job of \(k\).

### Sanity checks
- \(k = n\): the mean of \(y\) everywhere, \(n/k = 1\) parameter. \(k = 1\): zero training error, \(n\) parameters.
- \(h \to \infty\): all weights equal, the mean of \(y\). \(h \to 0\): all the weight on the nearest row.
- Low signal: if the signal explains 1% of the variance, the noise in the prediction, \(\sigma^2/k\), only drops to
  the size of the signal at \(k \approx 100\). Noisy data force large neighbourhoods.
- Curse of dimensionality: for data uniform in a unit cube in \(d\) dimensions, a sub-cube holding a fraction
  \(r\) of the points has side \(r^{1/d}\). With \(d = 10\), capturing 1% of the data needs side 0.63. "Local"
  neighbourhoods span most of the range of every feature.

### Usual mistakes
- Judging \(k\) by training error. \(k = 1\) always wins there.
- Leaving features in their raw units. Distance is dominated by the column with the largest scale; standardise
  first, with training statistics.
- Sorting by distance alone and letting the sort decide ties arbitrarily.
- Returning the weighted **sum** for the kernel, not the weighted mean.
- Exponentiating the raw exponents. Far from the data every weight underflows to 0.0 and the ratio becomes 0/0,
  although it is perfectly well defined. Subtract the smallest exponent from all of them first: the weights are
  only needed up to a common factor, the largest becomes 1, and far away the answer tends to the nearest row's
  target.

### Follow-ups an interviewer asks next
- How do you choose \(k\) or \(h\)? (Cross-validation. Leave-one-out is cheap here: drop each point from its own
  neighbour list.)
- Why does a linear model often beat this on financial data? (It spends \(p\) parameters, not \(n/k\), so its
  variance is far lower; with weak signals variance is what decides.)
- What does the 1-nearest-neighbour rule look like in classification? (Each training point owns the region
  closer to it than to any other: a Voronoi tessellation.)
- Where else does the same rescaling appear? (Softmax, mixture responsibilities, likelihood ratios: anywhere a ratio
  of exponentials is needed, as in this topic's logistic and the statistics topic's EM problem.)
