### The idea
Gradient descent improves a vector of coefficients by stepping against the gradient of the loss. Boosting does
the same thing to a **function**. For squared error the gradient with respect to each fitted value is minus the
residual, so "step against the gradient" means "add a little of the residual". The residual is only known at the
training points, so each round adds the simple function that best imitates it: here a stump. The learning rate
is the step size.

### Derivation
Take \(L(F) = \tfrac12 \sum_i (y_i - F(x_i))^2\) and treat the \(n\) fitted values as the unknowns:

$$-\frac{\partial L}{\partial F(x_i)} = y_i - F(x_i) = r_i .$$

Round \(m\) fits \(h_m\) to \((x_i, r_i)\) by least squares over stumps, and sets \(F_m = F_{m-1} + \eta\, h_m\). The
best stump for a split into \(L\) and \(R\) predicts the side means \(\bar r_L, \bar r_R\), and by *The Best Split*
its gain is

$$G_m = n_L \bar r_L^2 + n_R \bar r_R^2 = \frac{n_L n_R}{n}\,(\bar r_L - \bar r_R)^2 ,$$

using the fact that residuals always sum to zero (true after round 0, and each stump removes a total of
\(\eta(n_L \bar r_L + n_R \bar r_R) = 0\)).

**What one round buys.** On a side with mean \(\bar r\), replacing \(r_i\) by \(r_i - \eta \bar r\) changes the sum
of squares from \(\sum (r_i - \bar r)^2 + n\bar r^2\) to \(\sum (r_i - \bar r)^2 + n(1-\eta)^2 \bar r^2\). Adding both
sides,

$$\mathrm{SSE}_{m} = \mathrm{SSE}_{m-1} - \eta\,(2 - \eta)\, G_m .$$

So the training error never rises for \(0 < \eta \le 1\), and it falls whenever any split has positive gain.

**Implementation.** Sort by \(x\) once and keep the residuals in that order. Each round is then one sweep with a
running sum, and one pass to update the residuals: \(O(n)\) per round. Store each stump as
(threshold, left value, right value) so that new points can be scored.

### Sanity checks
- A perfect step: \(G\) is the whole SSE, so \(\mathrm{MSE}_m = \mathrm{MSE}_0\,(1-\eta)^{2m}\): 4, 1, 0.25, … at
  \(\eta = \tfrac12\).
- Repeated \(x\) values cap what any stump can explain: the curve flattens at the within-group variance (1.0 in
  the `[2, 1, 2, 1]` example).
- With all \(x\) distinct there is no such floor: 30 points of **pure noise** are fitted to a training MSE of
  0.017 (from 0.79) by 200 full steps. Training error measures effort, not skill.
- Halving the training error of that noise takes 10 rounds at \(\eta = 1\), 165 at \(\eta = 0.1\) and 338 at
  \(\eta = 0.05\): for small rates, rounds scale like \(1/\eta\).

### Usual mistakes
- Fitting each stump to \(y\) instead of the current residuals: every round then adds the same stump.
- Scaling the starting mean by \(\eta\), or forgetting \(\eta\) when predicting at new points.
- Sending a point on the threshold left, or putting the threshold on a data value.
- Recomputing every candidate split from scratch each round (\(O(n^2)\)), or re-predicting from all stumps to
  get the residuals (\(O(\text{rounds}^2 \cdot n)\) in total).

### Why the learning rate is shrinkage
A full step fits each stump's two means exactly, noise included. Taking a fraction \(\eta\) of every stump
means no single split is trusted; the final model is a sum of many small, slightly different steps, which is
smoother and has lower variance. The price is more rounds. In practice \(\eta\) is set small (0.01 to 0.1) and
the **number of rounds** becomes the parameter chosen on validation data: early stopping.

### Why trees overfit financial data, and what people do
Each split is the best of many candidates, and the best of many always looks good: on pure noise it "gains"
four to five times what a split chosen in advance would. When the true signal explains half a percent of the
variance, that search bias is larger than the signal. A simulation at that signal level with 500 rows and
\(\eta = 0.1\): 200 rounds cut the training MSE by 6% and **raised** the test MSE by 1.6%, getting worse at every
checkpoint from round 0 on.

The standard defences all cut variance: very shallow trees (stumps, depth 2 or 3); large minimum leaf sizes, so
each leaf mean averages hundreds of rows; a small learning rate with early stopping, validated by walk-forward
or purged splits rather than shuffled K-fold; subsampling rows and features each round; a penalty on leaf
values; and, as a check, a linear model that the boosted one has to beat out of sample.

### Follow-ups an interviewer asks next
- What changes for another loss? (Fit the stump to the negative gradient: \(\operatorname{sign}(r_i)\) for absolute
  error, \(y_i - p_i\) for logistic loss. Leaf values then need their own small optimisation.)
- How is this different from a random forest? (A forest averages deep trees grown independently on resampled
  data, which reduces variance. Boosting adds shallow trees in sequence, which reduces bias.)
- What is the linear analogue? (Forward stagewise regression: repeatedly nudge the coefficient of the feature
  most correlated with the residual. With tiny steps its path is close to the lasso path.)
- With several features? (Each round takes the best split over all features. The cost per round becomes
  \(O(n \cdot p)\) after sorting every feature once.)
