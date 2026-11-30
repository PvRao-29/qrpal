### The idea
"95% confidence" is a claim about a procedure: for every true \(p\), the interval should contain \(p\) with
probability 0.95. For a binomial that probability is a finite sum, so it can be computed exactly: add up the
probabilities of the outcomes \(k\) whose interval contains \(p\). Two observations make it tractable. The covering
outcomes form a run of consecutive integers (the inequality is a quadratic in \(k\)). And as \(p\) moves, the run only
changes when \(p\) crosses an interval endpoint, so the coverage is a smooth function with jumps, and its worst case
sits at a jump.

### Derivation
**Which outcomes cover \(p\).** \(|k/n - p| \le z\sqrt{k(n-k)}/n^{3/2}\) squares to
\(k^2(1 + z^2/n) - k(2np + z^2) + n^2p^2 \le 0\). The discriminant simplifies to \(z^2(z^2 + 4np(1-p))\), so

$$k_{1,2} = \frac{2np + z^2 \mp z\sqrt{z^2 + 4np(1-p)}}{2(1 + z^2/n)}, \qquad C(p) = P(\lceil k_1\rceil \le X \le \lfloor k_2\rfloor).$$

(The roots are only known to rounding, so settle the integers next to them with the direct inequality.)

**Worst case.** Breakpoints are the \(2(n-1)\) endpoints \(k/n \pm z\sqrt{k(n-k)}/n^{3/2}\). Between consecutive
breakpoints the run \(\{a, \dots, b\}\) is fixed and

$$\frac{d}{dp}P_p(a \le X \le b) = n\big[\mathrm{pmf}_{n-1}(a - 1) - \mathrm{pmf}_{n-1}(b)\big],$$

whose sign changes once (the ratio of the two pmfs is monotone in \(p\)): the function rises then falls. So its
infimum on the piece is at an end, approached from inside the piece. Evaluate each piece's sum at both ends and
take the minimum over all pieces. At a jump the coverage drops by a whole pmf term, so the infimum is a one-sided
limit, never attained.

**Score interval.** \(p\) is covered iff \((k - np)^2 \le z^2np(1-p)\): the run \(np \pm z\sqrt{np(1-p)}\), centred on the
mean. Its coverage hovers around the nominal level instead of collapsing.

### Sanity checks
- \(n = 10\), \(p = \tfrac12\): Wald covers with outcomes 3 to 7, 89.1%; score with 2 to 8, 97.9%.
- \(n = 100\), \(p = 0.05\): Wald 87.7%, score 96.6%. The infimum of Wald over \([0.01, 0.99]\) at \(n = 100\) is 63%.
- As \(p \to 0\), the only covering outcomes are \(1 \le k \le z^2\), so Wald's coverage tends to 0: at \(np = 10^{-4}\) it
  is \(10^{-4}\). The score interval's coverage tends to 1 there (\(k = 0\) covers).
- Even at \(p = \tfrac12\) and \(n\) in the hundreds the Wald coverage oscillates by a percentage point or two as \(n\) changes
  by one: "lucky" and "unlucky" \(n\).

### Usual mistakes
- Simulating: the jumps and the tiny coverages near 0 need the exact sum.
- Scanning a grid of \(p\) for the worst case: a grid misses the one-sided limits at the jumps, and reports a
  number that is too high.
- Assuming the covering outcomes are symmetric around \(np\) (they are for the score interval, not for Wald).
- Summing pmfs with `math.comb(n, k) * p**k * ...` at \(n = 10^5\) (overflow), or with differences of `lgamma`
  values near \(10^6\), which keep only about nine digits: Loader's saddle-point form of the pmf (or a careful recursion)
  keeps them.

### Follow-ups an interviewer asks next
- *How would you fix Wald cheaply?* Agresti-Coull: add \(z^2/2\) successes and \(z^2/2\) failures ("add two and two"
  at 95%) and use Wald around that centre.
- *Which interval guarantees at least 95% everywhere?* Clopper-Pearson (inverting the exact binomial test), at the
  price of being conservative, often 97% or more.
- *Why does this matter for a hit rate of a strategy?* With 200 trades and a hit rate near 52%, Wald is fine; with
  a rare event (a 0.5% default or fill rate) it is badly wrong.
- *Does the oscillation go away?* Slowly: the coverage converges to 95% but keeps \(O(1/\sqrt{n})\) lattice wiggles.
