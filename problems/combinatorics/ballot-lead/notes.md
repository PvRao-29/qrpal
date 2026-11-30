### The idea
Score an A ballot as \(+1\) and a B ballot as \(-k\). "A is \(k\)-ahead after every ballot" means every partial sum of
the sequence is positive, and the total is \(s = a - kb\). The cycle lemma says that among the \(a + b\) cyclic
rotations of any such sequence with positive total, **exactly \(s\)** have all partial sums positive. Rotations
spread every sequence evenly over all the others, so the good sequences are the fraction \(s/(a+b)\).

### Derivation
**Cycle lemma.** Write the sequence around a circle. Somewhere a B is preceded (cyclically) by at least \(k\) A's;
take such a block of \(k\) A's followed by that B. Its contribution is \(k - k = 0\), and no position inside it can
be a good start (starting at one of its A's, the partial sum reaches at most \(k - 1\) before the B knocks it to
\(\le 0\); starting at the B is negative at once). Deleting the block does not change which of the other positions
are good starts, since every partial sum that passes over the block sees it whole and it adds 0. Repeat until no
B is left: \(s\) A's remain, and every one of them is a good start. So exactly \(s\) of the \(a + b\) rotations work.

**Counting.** Arrange all \(\binom{a+b}{a}\) sequences in rotation classes. A class of a sequence with period \(d\)
contains \(d\) distinct sequences and, by the lemma applied to one period, \(s\,d/(a+b)\) good ones. Summing:

$$\#\{\text{good}\} = \frac{a - kb}{a + b}\binom{a+b}{a}, \qquad P = \frac{a - kb}{a+b} \quad (a > kb),$$

and 0 when \(a \le kb\) (the final count already fails).

**Follow-up.** Ties happen only after an even number of ballots. With \(I_j\) the indicator of a tie after \(2j\)
ballots, \(P(I_j = 1)\) is the hypergeometric probability that the first \(2j\) ballots split \(j\)–\(j\):

$$E[\text{ties}] = \sum_{j=1}^{\min(a,b)} \frac{\binom{2j}{j}\binom{a+b-2j}{a-j}}{\binom{a+b}{a}}.$$

Compute the terms by their ratio, not as huge binomials.

### Sanity checks
- \(k = 1\): \((a-b)/(a+b)\), the classical ballot answer; 1 when \(b = 0\).
- \(a = kb + 1\): the probability is \(1/(a+b)\), the smallest possible positive value.
- \(a = b = n\): since \(\sum_{j=0}^{n}\binom{2j}{j}\binom{2n-2j}{n-j} = 4^n\), the expectation is exactly
  \(4^n/\binom{2n}{n} - 1 \approx \sqrt{\pi n} - 1\). A million-ballot dead heat has about 1,252 level moments: ties are
  common, but they grow only like \(\sqrt n\).

### Usual mistakes
- Using the reflection argument with \(k > 1\): reflecting a path of \(-k\) steps does not give a path of the same
  kind, so "reflect at the first bad point" no longer pairs paths up.
- Treating "\(\ge\)" and "\(>\)" interchangeably. The weak version (A never behind) has a different answer.
- Counting the start (zero ballots, 0–0) as a tie.
- Forming \(\binom{a+b}{a}\) in floats for the follow-up: it overflows long before \(10^6\).

### Follow-ups an interviewer asks next
- *Probability A is never behind (ties allowed), \(k = 1\)?* \((a - b + 1)/(a + 1)\).
- *Expected number of lead changes?* Use the same indicator idea on the moments right after a tie.
- *Does the cycle lemma need integer \(k\)?* It needs the down-steps to be multiples of the up-step; for a rational
  factor rescale the steps.
