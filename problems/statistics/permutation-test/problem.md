---
title: Exact Permutation Test
difficulty: Hard
order: 14
minutes: 45
tags: permutation test, p-value, dynamic programming, exchangeability
refs: MIT Quant Bible, §4.5 (The Econometrics Perspective: randomized trials and testing two sample means); Max Dama on Automated Trading, §6.2 (Multiple Strategies: spurious correlation); Zhou, ch. 5.3 (Dynamic programming)
---
A signal was switched on for some days and off for the others. `a` holds the daily P&L (in whole ticks) of
the "on" days and `b` that of the "off" days, and the mean of `a` is higher. Luck?

A permutation test answers without assuming any distribution for the P&L. If the labels carry no
information, then the \(n_a + n_b\) numbers would have been just as likely to be split any other way. A
**relabeling** keeps the pooled numbers and chooses which \(n_a\) of them are called "a"; the rest are "b".
There are \(\binom{n_a + n_b}{n_a}\) relabelings (they choose *positions*, so equal values count separately),
all equally likely under the null, and the split you observed is one of them.

Return the **exact one-sided p-value**: the fraction of all relabelings in which
\(\operatorname{mean}(a^*) - \operatorname{mean}(b^*)\) is **at least** the observed
\(\operatorname{mean}(a) - \operatorname{mean}(b)\). Ties count, and so does the observed split itself.

```
perm_p_value(a: list, b: list) -> float
```

### Example
```
perm_p_value([6, 11], [0, 2, 8]) -> 0.2
perm_p_value([10, 11, 12], [1, 2, 3]) -> 0.05
```

In the first call there are \(\binom52 = 10\) relabelings. The observed one has means 8.5 and 3.33. Only one
other does as well: calling 11 and 8 "a" gives 9.5 against 2.67. So the p-value is \(2/10\). In the second
call the observed split is the single most extreme of \(\binom63 = 20\).

### The catch
With 30 values a side there are \(\binom{60}{30} \approx 1.2 \times 10^{17}\) relabelings, so you cannot list
them, and sampling random relabelings will not reach the tolerance. You have to **count** the relabelings
on each side of the observed one without visiting them. The values are small integers; use that.

### Follow-up: two-sided
Return the fraction of relabelings in which the **absolute** difference in means,
\(|\operatorname{mean}(a^*) - \operatorname{mean}(b^*)|\), is at least the observed absolute difference.

```
perm_p_value_two_sided(a: list, b: list) -> float
```

```
perm_p_value_two_sided([6, 11], [0, 2, 8]) -> 0.3     # not twice 0.2
perm_p_value_two_sided([5], [1, 2, 3, 4])  -> 0.4     # calling 1 "a" gives -2.5, which ties with +2.5
```

Exact ties are common here (with equal group sizes every relabeling has a mirror image with exactly the
opposite difference), and a tie must count. Decide every comparison exactly: two means that are equal as
fractions, such as \(35/12\) computed two different ways, need not be equal as floats.

### Constraints
- \(1 \le n_a, n_b \le 30\). Every value is an integer, and the largest and smallest of the pooled values
  differ by at most 40.
- Answers are checked to a **relative** tolerance of \(10^{-9}\) with no absolute allowance: some p-values in
  the tests are below \(10^{-10}\), and none is zero. Count with exact integers and divide once at the end
  (one minus a floating-point sum is not accurate enough for a tail that small).

### What the interviewer is probing
- Can you reduce "difference in means at least as large" to a statement about one integer, and then see the
  counting problem underneath?
- Do you choose a state for the count that makes it polynomial, and can you give its cost?
- Do you know what the test assumes (exchangeability under the null) and why shuffling a return series
  usually violates it?
