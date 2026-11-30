### The idea
Look at how a tiling ends. The rightmost column (or two) can be finished in only a few ways, and each way leaves a
smaller board of a kind you have already named, sometimes with a jagged edge, which you name too. That gives a
linear recurrence of fixed order, and any such recurrence is a power of its companion matrix, so term \(10^{18}\)
costs about 60 matrix squarings.

### Derivation
**3 x n.** Let \(a_n\) be the full board and \(b_n\) the board with one corner of its last column missing. The last
column is three horizontal dominoes (\(a_{n-2}\)) or a vertical domino plus a horizontal one, two mirror cases, each
leaving \(b_{n-1}\). With a corner missing, the other two cells are a vertical domino (\(a_{n-1}\)) or two horizontal
dominoes (\(b_{n-2}\)):

$$a_n = a_{n-2} + 2b_{n-1}, \qquad b_n = a_{n-1} + b_{n-2} \;\Longrightarrow\; a_n = 4a_{n-2} - a_{n-4},$$

with \(a_0 = 1\), \(a_2 = 3\): 1, 3, 11, 41, 153, 571.

**2 x n with L-trominoes.** Let \(t_n\) be the full board and \(p_n\) the board with one extra cell sticking out on the
right. A full board ends in a vertical domino, two horizontal dominoes, or an L that leaves a jagged edge (two
orientations); a jagged board ends in a horizontal domino or an L:

$$t_n = t_{n-1} + t_{n-2} + 2p_{n-2}, \quad p_n = p_{n-1} + t_{n-1} \;\Longrightarrow\; t_n = 2t_{n-1} + t_{n-3}.$$

**4 x n, and the general method.** A *profile* is the set of cells of the next column already covered by dominoes
sticking out of the current one. The number of ways to go from profile \(s\) to profile \(s'\) in one column defines a
transfer matrix \(T\), and the count is \((T^n)_{00}\). For width 4 only 6 profiles are reachable, and the sequence obeys
\(a_n = a_{n-1} + 5a_{n-2} + a_{n-3} - a_{n-4}\) (1, 1, 5, 11, 36, 95, 281). You can power \(T\) directly.

**Fast powers.** Put \((a_{k}, \dots, a_{k-r+1})\) in a vector; one step is multiplication by the companion matrix. Square
and multiply over the bits of \(n\), reducing mod `mod` after every product. Negative coefficients are fine: reduce
them into \(0..\text{mod}-1\) first.

### Sanity checks
- Growth rates: \(2 + \sqrt3 \approx 3.73\) per two columns for 3 x n, so \(\approx 1.93\) per column; about 2.2 per column for the
  tromino strip; 2 x n with dominoes only is Fibonacci, \(\approx 1.618\).
- Parity: a 3 x n board with \(n\) odd has an odd number of cells.
- The count mod 2 of 3 x n tilings is 1 for every even \(n\) (\(a_n = 4a_{n-2} - a_{n-4}\) is \(a_{n-4}\) mod 2).

### Usual mistakes
- Forgetting the jagged-edge state and guessing the recurrence from three terms.
- Double-counting mirror images, or missing one of the two mirror cases.
- Matrix power with the vector in the wrong order (off by one in the exponent): test \(n\) below the order.
- Taking `%` only at the end: the intermediate integers grow without bound.

### Follow-ups an interviewer asks next
- *Domino tilings of an \(m \times n\) board in general?* Transfer matrix over \(2^m\) profiles; Kasteleyn's product formula
  gives a closed form.
- *Expected number of vertical dominoes in a uniformly random 2 x n tiling?* Differentiate the generating function
  with a marker for vertical pieces.
- *Recurrence of order \(r\) with \(n = 10^{18}\) and \(r = 1000\)?* Matrix power is \(O(r^3\log n)\); polynomial methods
  (Kitamasa, Fiduccia) get \(O(r^2\log n)\).
