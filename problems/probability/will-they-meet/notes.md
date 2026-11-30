### The idea
Two independent uniform times are one uniformly random point in the unit square, so a probability is an area.
Draw the region where they *miss*: it is two right triangles in opposite corners.

### Derivation
Let \(x\) and \(y\) be the arrival times of A and B, and \(a, b\) their waits. They miss when

- \(y - x > a\) (B comes after A has left): the triangle above the line \(y = x + a\), legs \(1-a\), area \((1-a)^2/2\);
- \(x - y > b\) (A comes after B has left): the triangle below \(y = x - b\), area \((1-b)^2/2\).

$$P(\text{meet}) = 1 - \frac{(1-a)^2}{2} - \frac{(1-b)^2}{2}.$$

With equal waits \(w\) this is \(1 - (1-w)^2 = 2w - w^2\); for \(w = 1/4\), \(7/16\).

**Stick.** The pieces close up into a polygon exactly when the longest is shorter than the rest combined, i.e.
when no piece is \(\ge 1/2\). Two pieces cannot both be that long, so the events \(E_i = \{\text{piece } i \ge 1/2\}\)
are disjoint and their probabilities add. The pieces are exchangeable, and the leftmost one is \(\ge 1/2\) iff
all \(n-1\) cuts fall in the right half, probability \(2^{-(n-1)}\). So

$$P(\text{polygon}) = 1 - \frac{n}{2^{\,n-1}}.$$

**Circle link.** Drop \(n\) points uniformly on a circle of circumference 1 and cut the circle open at the first
point. The other \(n-1\) points are now uniform cuts of a unit stick, so the \(n\) arcs between neighbours are
distributed like the \(n\) stick pieces. The points fit in some semicircle iff one arc is \(\ge 1/2\). Hence
\(P(\text{all in a semicircle}) = n/2^{n-1}\), the complement of the polygon answer.

### Sanity checks
- \(a = b = 0\) gives 0, \(a = b = 1\) gives 1, \((1, 0)\) gives \(1/2\).
- For small \(w\) the answer is about \(2w\): B has to land in a window of width \(2w\) around A.
- \(n = 2\) gives 0, \(n = 3\) gives \(1/4\), \(n = 4\) gives \(1/2\), and the probability tends to 1.

### Usual mistakes
- Answering \(2w\) and forgetting that the band is clipped at the corners of the square.
- With unequal waits, attaching a wait to the wrong triangle. It is the *earlier* arrival whose patience counts.
- Solving "break the stick, then break one of the pieces again": a different experiment with a different answer.
- Adding \(P(E_i)\) without checking disjointness. For "some piece \(\ge 1/3\)" you need inclusion-exclusion.

### Follow-ups an interviewer asks next
- What common wait gives even odds? (\(1 - (1-w)^2 = 1/2\), so \(w = 1 - 1/\sqrt2 \approx 17.6\) minutes.)
- Three friends, each waiting \(w\): chance all three are there at once? (The range of three uniforms is \(\le w\): \(3w^2 - 2w^3\).)
- \(P(\text{longest piece} \ge x)\) in general? (\(\sum_{j \ge 1} (-1)^{j+1} \binom{n}{j} (1 - jx)_+^{\,n-1}\).)
- Break the stick once, then break the longer piece: triangle probability? (\(2\ln 2 - 1 \approx 0.386\).)
