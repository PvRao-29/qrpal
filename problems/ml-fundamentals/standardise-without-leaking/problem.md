---
title: Standardise Without Leaking
difficulty: Easy
order: 2
minutes: 10
tags: standardisation, leakage, features
refs: Max Dama on Automated Trading, §5.3 (Pitfalls: timetravel) and §4.8 (Toolbox: normalisation; fitting on the entire set); Palomar, Backtesting Portfolios (k-fold cross-validation backtesting: leakage)
---
Most models want features on a common scale, so each column is turned into a z-score: subtract a mean, divide by a
standard deviation. The only question that matters is **which rows the mean and standard deviation come from**.
The rule: they are fitted on the training rows and then *applied*, unchanged, to every other row.

`X_train` is a list of \(n \ge 2\) rows, each a list of \(p\) numbers.

```
fit_scaler(X_train: list) -> list           # [means, sds]: two lists of p numbers
transform(X: list, scaler: list) -> list    # same shape as X
```

- `fit_scaler` returns the mean of each column and its **sample** standard deviation (divide by \(n - 1\)). A
  constant column has standard deviation `0.0`; return it as it is.
- `transform` maps each entry \(x\) of column \(j\) to \((x - \text{mean}_j)/\text{sd}_j\) using the numbers in
  `scaler` (the output of `fit_scaler`), whatever rows `X` contains. A column whose stored sd is 0 carries no
  information: map every entry of it to `0.0`.

### Example
```
X_train = [[1, 10], [2, 10], [3, 10]]

scaler = fit_scaler(X_train)            -> [[2.0, 10.0], [1.0, 0.0]]
transform(X_train, scaler)              -> [[-1.0, 0.0], [0.0, 0.0], [1.0, 0.0]]
transform([[4, 12], [2, 10]], scaler)   -> [[2.0, 0.0], [0.0, 0.0]]       # new rows, old statistics
```

### Follow-up: how big is the leak?
The tempting shortcut is to standardise the whole data set at once, test rows included. Then every feature value
has been shaped by rows the model is not supposed to have seen. Make that visible for one row.

For each column, compute the z-score of the **first test row** in two ways:

- **clean**: with the mean and sd of `X_train` only;
- **leaky**: with the mean and sd of all the rows of `X_train` and `X_test` pooled together.

Return the difference, clean minus leaky, for each column.

```
leak_gap(X_train: list, X_test: list) -> list      # p numbers
```

In either version a column whose sd is 0 gets a z-score of 0, as in `transform`.

```
leak_gap([[1], [2], [3]], [[10]]) -> [6.530306]      # clean z = 8.0, leaky z = 1.469694
leak_gap([[1], [2], [3]], [[2]])  -> [0.0]
```

In the first call the test value is eight training standard deviations out. Pooled, it drags the mean towards
itself and inflates the standard deviation, and comes out looking unremarkable.

### Constraints
- \(2 \le n \le 60\) training rows, \(1 \le p \le 5\), and at least one test row.
- Sample standard deviation everywhere (\(n - 1\); for the pooled version, the pooled row count minus 1).
- Constant columns in the tests hold integers, so their sd comes out as exactly `0.0`.
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you fit preprocessing on the training rows only, and re-fit it inside every cross-validation fold?
- Can you state the general rule this is an instance of: every number that goes into a feature must be computable
  at the moment the prediction is made?
- Do you know which direction the leak pushes: does the test set look more or less like the training set than it
  should?
- For a time series, what replaces "the training rows"? (A trailing or expanding window that ends before the
  row being scaled.)
