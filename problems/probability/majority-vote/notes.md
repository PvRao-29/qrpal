### The idea
The number of correct voters is a sum of independent but *non-identical* coin flips (a Poisson-binomial
variable). There is no closed form, but its distribution can be built one voter at a time: the distribution of
the count among the first \(i\) voters is all you need to get it for \(i + 1\).

### Derivation
Let \(f_i(j) = P(\text{exactly } j \text{ of the first } i \text{ voters are correct})\), with \(f_0(0) = 1\).
Voter \(i+1\) either leaves the count alone or raises it by one:

$$f_{i+1}(j) = f_i(j)\,(1 - p_{i+1}) + f_i(j-1)\,p_{i+1}.$$

After \(n\) steps

$$P(\text{exactly } k) = f_n(k), \qquad P(\text{majority correct}) = \sum_{j > n/2} f_n(j) = \sum_{j = \lfloor n/2 \rfloor + 1}^{n} f_n(j).$$

That is \(O(n^2)\) time and \(O(n)\) memory. It is the same as multiplying out \(\prod_i (1 - p_i + p_i z)\) and
reading off the coefficients.

Three voters \([p, p, \tfrac12]\): both experts right (\(p^2\)), or exactly one right and the coin right
(\(2p(1-p)\cdot\tfrac12\)). Total \(p^2 + p - p^2 = p\). When the experts agree the third vote is irrelevant;
when they split, the coin picks the correct one half the time.

### Sanity checks
- Equal voters reduce to a binomial tail. For \(n = 3\): \(3p^2 - 2p^3\), which is \(0.972\) at \(p = 0.9\).
- All \(p_i = \tfrac12\): exactly \(\tfrac12\) for odd \(n\); less for even \(n\) because ties are lost
  (\(\tfrac14\) for \(n = 2\), \(\tfrac5{16}\) for \(n = 4\)).
- The \(f_n(j)\) sum to 1, with mean \(\sum p_i\) and variance \(\sum p_i(1-p_i)\).
- Condorcet: 101 voters who are each right 60% of the time are right together about 97.9% of the time.

### Usual mistakes
- Averaging the \(p_i\) and using a binomial. The mean matches but the variance does not.
- Counting a tie as a win (\(\ge n/2\) instead of \(> n/2\)).
- Updating the array in place from left to right, which reuses an already-updated \(f(j-1)\). Go right to left
  or build a new list.
- Enumerating \(2^n\) outcomes.

### Follow-ups an interviewer asks next
- Faster than \(O(n^2)\)? (Multiply the linear factors by divide and conquer with FFT: \(O(n \log^2 n)\).)
- A quick estimate for large \(n\)? (Normal with mean \(\sum p_i\), variance \(\sum p_i(1-p_i)\), continuity-corrected.)
- Replace the coin flipper by a third expert: better than \(p\)? (Yes when \(\tfrac12 < p < 1\): \(3p^2 - 2p^3 - p = p(2p-1)(1-p)\).)
- What if the voters' errors are correlated? (The gain from voting shrinks; with a shared error source, accuracy stops improving as \(n\) grows.)
