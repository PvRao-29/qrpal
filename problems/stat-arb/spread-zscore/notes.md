### The idea
Both conventions are free of look-ahead: the window ends at \(t\) either way. But a point that is inside its own
window drags the window's mean toward itself and inflates its standard deviation, so its z-score is squashed, and
there is a hard ceiling. A threshold tuned under one convention does not carry over to the other.

### Derivation
Let the \(k = w - 1\) other points have mean \(m_k\) and sample variance \(v_k\), and today's gap be
\(d = s_t - m_k = z\sqrt{v_k}\). Adding today:

- new mean \(m_w = m_k + d/w\), so today's distance from it is \(d\,k/w\);
- new sum of squares \((k-1)v_k + d^2 k/w\) (the usual one-point update), sample variance that over \(w - 1\).

$$z_{\text{incl}} = \frac{(k/w)\,z}{\sqrt{\big(k - 1 + z^2 k/w\big)/(w-1)}} .$$

It is increasing in \(z\), and as \(z \to \infty\) it tends to \(\dfrac{k/w}{\sqrt{k/(w(w-1))}} = \dfrac{w-1}{\sqrt w}\).

### Sanity checks
- \(w = 4\): the cap is 1.5, so with a 4-day inclusive window a 2-sigma entry never fires.
- \(w = 20\): cap 4.25; a 3-sigma day against the other 19 scores about 2.41 with itself included.
- \(w = 2\): the inclusive score is always \(\pm 1/\sqrt 2\) (or undefined): two points are each half a gap from their
  mean, which is \(1/\sqrt 2\) sample standard deviations.

### Usual mistakes
- Mixing divisors (population sd in one place, sample in another): the numbers in the examples are for \(w - 1\).
- Including today in the window and then reading the score against a threshold tuned without it.
- Testing a float for exact zero variance after a hedge with a non-integer \(\beta\): rounding makes "flat" a matter of
  tolerance unless the data are exact.

### Follow-ups an interviewer asks next
- *Which convention is right?* Excluding today is the natural "how unusual is today against the past" question.
  Including it is common in code because it is one rolling call; it is fine if thresholds are set under it.
- *Do you also need \(\beta\) from the past?* Yes: a full-sample \(\beta\) is look-ahead even with a perfect window
  convention (see "Pairs Spread").
- *What about an EWMA mean and variance?* The same squashing applies with the weight of today, \(\alpha\), in place
  of \(1/w\).
