---
title: Logistic Regression by Newton's Method
difficulty: Hard
order: 10
minutes: 30
tags: logistic regression, maximum likelihood, newton's method
refs: Bester, Interview Primer, ch. 3.3 (Logistic regression); Zhou, ch. 3.4 (Newton's method); Kolter & Do, Linear Algebra Review, §4.2 (the Hessian)
---
Outcomes are binary, \(y_i \in \{0, 1\}\), each with a feature vector \(x_i\) (row \(i\) of \(X\), \(p\) numbers).
The model is

$$P(y_i = 1) = p_i = \sigma(x_i^\top b), \qquad \sigma(z) = \frac{1}{1 + e^{-z}} ,$$

with no intercept unless \(X\) carries a column of ones. It is fitted by minimising the **mean negative
log-likelihood**

$$L(b) = -\frac1n \sum_{i=1}^{n} \Big[\, y_i \log p_i + (1 - y_i) \log (1 - p_i) \Big] \qquad \text{(natural logs).}$$

Derive the gradient of \(L\) and return the loss together with it:

```
log_loss_and_gradient(X: list, y: list, b: list) -> list      # [L(b), [dL/db_0, ..., dL/db_{p-1}]]
```

Your function must stay accurate when the scores \(x_i^\top b\) are in the hundreds. Evaluating the formula above
literally then overflows, or takes the log of zero.

### Example
```
X = [[1, 0], [1, 1], [1, 2], [1, 3]]      y = [0, 1, 0, 1]

log_loss_and_gradient(X, y, [0, 0]) -> [0.693147, [0.0, -0.25]]       # log 2: every p_i is 1/2
log_loss_and_gradient([[1000], [-1000]], [0, 1], [1]) -> [1000.0, [1000.0]]
```

### Follow-up: Newton's method
Setting the gradient to zero cannot be solved in closed form. Newton's method uses the Hessian \(\nabla^2 L\) as
well:

$$b \;\leftarrow\; b - \big[\nabla^2 L(b)\big]^{-1}\, \nabla L(b) .$$

Derive the Hessian and return \(b\) after exactly `steps` full Newton steps starting from \(b = 0\). No line
search, no damping; `steps = 0` returns all zeros.

```
newton_fit(X: list, y: list, steps: int) -> list
```

```
newton_fit(X, y, 1) -> [-1.2, 0.8]
newton_fit(X, y, 2) -> [-1.355983, 0.903989]
newton_fit([[1], [1], [1], [1]], [1, 1, 1, 0], 20) -> [1.098612]       # log 3, the log-odds of 3/4
```

### Constraints
- \(1 \le n \le 16\), \(1 \le p \le 4\), \(0 \le\) `steps` \(\le 30\).
- In every `newton_fit` test \(X\) has full column rank and the two classes overlap (no perfect separation), so
  the Hessian is invertible at every step.
- `log_loss_and_gradient` is checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\) where the
  answer is zero); `newton_fit` to \(10^{-6}\).

### What the interviewer is probing
- Can you differentiate the log-likelihood cleanly and land on a gradient you can explain in words?
- Do you spot the numerical trap in \(\log(1 + e^{z})\) and remove it yourself?
- Do you know why there is no closed form, why the loss is convex, and why Newton's method here is called
  iteratively reweighted least squares?
- Can you say what goes wrong when the classes are perfectly separable, and how the coefficients are tested for
  significance?
