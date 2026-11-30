### The idea
Training error cannot choose a penalty, because it always prefers \(\lambda = 0\). Cross-validation replaces it with
an error measured on rows the fit never saw, and reuses the data so that every row gets one turn as unseen. The
whole method is one rule applied without exception: **nothing that touches a held-out row may influence the
model that predicts it.**

### Derivation
With \(n = qk + r\) and \(0 \le r < k\), folds \(0, \dots, r-1\) have \(q + 1\) rows and the others \(q\). For fold
\(f\) with test rows \(T_f\):

$$\hat b_{-f} = \big(X_{-f}^\top X_{-f} + \lambda I\big)^{-1} X_{-f}^\top y_{-f}, \qquad
e_f = \frac{1}{|T_f|} \sum_{i \in T_f} \big(y_i - x_i^\top \hat b_{-f}\big)^2, \qquad
m(\lambda) = \frac1k \sum_{f} e_f .$$

`best_lambda` is \(\arg\min m\). The fold scores also give a rough error bar, \(\mathrm{se} = \mathrm{sd}(e_f)/\sqrt k\),
and the one-standard-error rule takes the largest \(\lambda\) with \(m(\lambda) \le m(\hat\lambda) + \mathrm{se}(\hat\lambda)\).
The curve \(m(\lambda)\) is usually flat near its minimum, so the exact minimiser is mostly noise; among models the
data cannot separate, the most shrunk has the least variance.

### Sanity checks
- \(\lambda \to \infty\): \(\hat b \to 0\), every forecast is 0, and \(m\) tends to the average over folds of the
  fold's mean \(y^2\).
- \(k = n\) is leave-one-out. For ridge it needs no refitting: the held-out residual is \(e_i/(1 - H_{ii})\) with
  \(H = X(X^\top X + \lambda I)^{-1} X^\top\).
- In the example each fold trains on two rows, so the \(\lambda = 0\) fits are wild (\(b = 1\) and \(b = 2\)) and a
  penalty of 5 cuts the error from 7.5 to 1.7. Too much (25) pushes it back up to 5.6.
- All-zero targets: every candidate scores 0, and the tie rule returns the largest.

### Usual mistakes
- Pooling all squared errors and dividing by \(n\). With unequal folds that is a different number.
- Fitting anything on all rows first: the scaler, the feature selection, the outlier limits. Each belongs inside
  the fold.
- Quoting \(m(\hat\lambda)\) as the expected future error. It is a minimum over candidates, so it is biased low.
  An untouched test set (or a second, outer loop of cross-validation) is needed for that.
- Shuffling. Here the statement forbids it; on time series it is the bug below.

### Follow-ups an interviewer asks next
- Why does K-fold mislead on time series? (Rows next to a test block are in the training set. If targets are
  autocorrelated or labels overlap in time, the model has in effect seen the answers. On an AR(1) with
  coefficient 0.9, "average the two nearest training neighbours in time" scores an \(R^2\) near 0.84 under
  shuffled 5-fold and has no forecasting ability at all.)
- What do you use instead? (Walk-forward splits, or K-fold with purging and an embargo: see *Walk-Forward Splits
  and Purged K-Fold* in the Backtesting topic.)
- How do you choose \(k\)? (Larger \(k\): training sets closer to full size, so less pessimistic, but more fits
  and more correlated folds. 5 or 10 is the usual compromise.)
- Is the standard error trustworthy? (Only roughly. The folds share training data, so their scores are
  correlated and the true uncertainty is larger.)
