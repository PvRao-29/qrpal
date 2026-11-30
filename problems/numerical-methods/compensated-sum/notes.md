### The idea
Each floating-point addition \(t = \mathrm{fl}(s + y)\) makes an error, but that error is itself a double and can
be **computed exactly** from \(s\), \(y\) and \(t\). Compensated summation keeps it and adds it back into the next
term. Pairwise summation instead arranges the additions so that each term goes through only \(\log_2 n\)
roundings rather than up to \(n\).

### Derivation
**Why the plain loop loses.** The \(k\)-th addition has relative error at most \(u = 2^{-53}\) of the partial sum
\(s_k\). Summed up, \(|\hat S - S| \le (n - 1)\,u \sum |x_i|\) to first order. With equal terms the partial sums grow
linearly and the errors add with a common sign, so the loss really is proportional to \(n\).

**Kahan.** Suppose \(|s| \ge |y|\) and \(t = \mathrm{fl}(s + y)\). Then \(t - s\) is exact (the two are within a
factor 2 of each other), and it equals the part of \(y\) that made it into \(t\). So \((t - s) - y\) is minus the
part of \(y\) that was lost, again exactly (it is small). Storing it in \(c\) and subtracting it from the next term
puts the lost bits back. The bound becomes

$$|\hat S - S| \le (2u + O(n u^2)) \sum_i |x_i|,$$

independent of \(n\) to first order.

**Neumaier.** If a term is larger than the running sum (\(1, 10^{100}, 1, -10^{100}\)), \((t - s) - y\) is no
longer the exact error. The fix is to take the error with respect to the larger operand: \((s - t) + x\) when
\(|s| \ge |x|\) and \((x - t) + s\) otherwise (Fast2Sum). Accumulate the errors in \(c\) separately and return
\(s + c\).

**Pairwise.** A balanced tree of additions: each term passes through about \(\log_2 n\) roundings, so
\(|\hat S - S| \le u \lceil \log_2 n \rceil \sum |x_i|\) to first order. Same O(n) cost as the loop; NumPy's `sum`
does a blocked version of this.

### Sanity checks
- 32,768 copies of `0.1`: plain loop off by \(\approx 6 \times 10^{-13}\) relative, Kahan and pairwise exact to the
  last bit or two.
- All three bounds multiply \(\sum |x_i|\), not \(|S|\). The **relative** error can be huge for any of them when the
  terms cancel (\(\sum |x_i| \gg |S|\)): that is the condition number of the sum, and no summation order removes it
  without extra precision.
- `math.fsum` returns the correctly rounded exact sum (it keeps a list of non-overlapping partials).

### Usual mistakes
- Writing `c = (t - s) - y` as `c = t - s - y` with a compiler or library that reassociates, or "simplifying" it to
  0 by algebra: on paper \(c\) is always 0.
- Forgetting to subtract `c` from the next term (`y = x - c`), so the compensation is computed and thrown away.
- Expecting Kahan to rescue a sum that cancels catastrophically; it only fixes the accumulation error.
- Pairwise with a large naive base case containing the biggest term: the loss inside that block is not reduced.

### Follow-ups an interviewer asks next
- What does Kahan cost? (Four flops per term instead of one, and a dependency chain that stops vectorisation;
  pairwise is nearly free.)
- How would you sum exactly? (Integers over a common denominator, `math.fsum`, or Shewchuk's expansion
  arithmetic.)
- Does sorting help? (Adding in increasing order of magnitude helps the plain loop for terms of one sign; for
  mixed signs it can make things worse.)
- Where does this matter in research code? (Cumulative P&L over millions of fills, a log-likelihood over a long
  history, a running mean in a streaming system.)
