### The idea
The two signs in \(-b \pm \sqrt{b^2 - 4ac}\) are not equally safe. The one that **adds** two numbers of the same
sign is accurate; the one that subtracts them cancels when \(\sqrt{b^2 - 4ac} \approx |b|\). Compute only the safe
combination and get the other root from the product of the roots, \(c/a\).

### Derivation
Let \(h = b/2\) and \(D = h^2 - ac\), so the roots are \((-h \pm \sqrt D)/a\). Define

$$q = -\bigl(h + \operatorname{sign}(h)\sqrt D\bigr),$$

a sum of two numbers with the same sign: no cancellation. Then \(x_1 = q/a\) is one root, and since
\(x_1 x_2 = c/a\), the other is \(x_2 = c/q\). Both are products and quotients of accurate numbers, so both have
small relative error.

**Overflow.** \(h^2\) overflows long before the roots do. Factor out the larger of \(h^2\) and \(|ac|\):

- If \(|h| \ge \sqrt{|a|}\sqrt{|c|}\): \(D = h^2 E\) with \(E = 1 - \bigl(a\,(c/h)\bigr)/h \in [0, 2]\), so
  \(\sqrt D = |h|\sqrt E\). (\(|a\,(c/h)| = |ac|/|h| \le |h|\), so nothing overflows.)
- Otherwise: \(D = cE\) with \(E = h\,(h/c) - a\), and \(\sqrt D = \sqrt{|cE|}\). (\(h^2/|c| < |a|\).)

A negative \(E\) (first branch) or \(cE < 0\) (second) means complex roots. The special cases: \(a = 0\) is linear;
\(c = 0\) gives \(0\) and \(-b/a\) directly.

### Sanity checks
- \(x^2 + 10^8 x + 1\): the roots multiply to 1 and add to \(-10^8\), so they are \(\approx -10^8\) and
  \(-10^{-8}\). The textbook formula computes \(-10^8 + \sqrt{10^{16} - 4}\): \(\sqrt{10^{16} - 4}\) is
  \(10^8 - 2 \times 10^{-8}\), which is not representable to better than \(1.5 \times 10^{-8}\) at that size.
- The digits lost by the textbook formula are about \(\log_{10}(b^2 / |4ac|)\): 16 for this example.
- Reversing the coefficients, \(c x^2 + b x + a\), inverts the roots. A good implementation preserves that
  symmetry; the textbook one does not.

### Usual mistakes
- Using `sign(b)` with `sign(0) = 0`: \(b = 0\) needs either sign, not neither.
- Computing \(x_2 = c/(a x_1)\) when \(x_1\) itself was computed from \(q\): one extra rounding, harmless, but
  \(c/q\) is cleaner.
- Testing `disc < 0` after it has already overflowed to `inf` or cancelled to garbage.
- Forgetting the \(a = 0\) and \(c = 0\) cases, or returning a double root once.
- Assuming the near-double-root case can be fixed by algebra: there the roots themselves are ill-conditioned
  (a change of one ulp in \(c\) moves them by \(\sqrt{u}\)), and only extra precision in \(b^2 - 4ac\) helps
  (Kahan's trick with a fused multiply-add).

### Follow-ups an interviewer asks next
- What is the condition number of a root? (For a simple root, \(|x\,\partial x/\partial c|\) and friends are
  moderate; at a double root they are infinite, so errors scale like the square root of the perturbation.)
- How would you check a root? (Substitute it back, scaled: \(|a x^2 + b x + c| / (|a| x^2 + |b x| + |c|)\) should
  be a few ulps.)
- Cubic or higher? (Use the eigenvalues of the companion matrix, or Newton polished from a bracket; the closed
  forms are even less stable.)
