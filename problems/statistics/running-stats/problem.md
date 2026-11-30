---
title: Running Mean and Variance
difficulty: Medium
order: 10
minutes: 25
tags: online algorithm, variance, numerical stability
refs: Max Dama on Automated Trading, §4.8 (Toolbox: fast online algorithms); Bester, Interview Primer, question 8
---
Values arrive one at a time and sometimes leave again (think of a rolling window over a price series). Keep
the mean and the variance of whatever is currently in the collection, in **constant time and memory per
operation**: no list of the values, no recomputation.

```
class RunningStats:
    add(x)        # put one value in
    remove(x)     # take out one occurrence of a value that was added earlier
    mean()        # mean of the current values; None if there are none
    variance()    # sample variance (divide by n - 1); None if there are fewer than two values
```

`add` and `remove` return nothing.

### Example
```
s = RunningStats()
s.add(1); s.add(2); s.add(3); s.add(4)
s.mean()      -> 2.5
s.variance()  -> 1.6666667      # 5 / 3
s.remove(4)
s.mean()      -> 2.0
s.variance()  -> 1.0
s.remove(1); s.remove(2)
s.variance()  -> None           # one value left
```

### The catch
Some tests feed values near \(10^9\) that differ from each other by a few units up to a few hundred, for
example

```
1000000004, 1000000007, 1000000013, 1000000016      # mean 1000000010, variance 30
```

The formula most people write first, \(\big(\sum x^2 - (\sum x)^2/n\big)/(n-1)\), returns garbage on that
input in double precision (it can even come out negative). Your update has to stay accurate there.

### Constraints
- `remove(x)` is only called with a value that is currently in the collection, passed as exactly the same
  float that was added.
- Up to about a thousand operations per test. Within one test all values are of similar size and spread; a
  test never adds a huge outlier and then removes it.
- Answers are checked against exact rational arithmetic to a relative tolerance of \(10^{-6}\) (and an
  absolute \(10^{-12}\) where the exact answer is zero).

### What the interviewer is probing
- Can you derive an update for the sum of squared deviations when the mean itself moves, and then run it
  backwards for a removal?
- Do you know why subtracting two nearly equal large numbers destroys precision, and can you spot where that
  happens in the textbook variance formula?
- Can you say when to divide by \(n\) and when by \(n - 1\)?
