### The idea
The dot product is the one operation that turns two vectors into geometry. It measures how much they point the
same way: \(u \cdot v = \lVert u \rVert \lVert v \rVert \cos\theta\). Lengths, angles, perpendicularity and
projections are all built from it.

### Derivation
**Cosine.** Apply the law of cosines to the triangle with sides \(u\), \(v\) and \(u - v\), and expand
\(\lVert u - v \rVert^2 = (u - v)\cdot(u - v)\):

$$\lVert u \rVert^2 + \lVert v \rVert^2 - 2\lVert u \rVert\lVert v \rVert\cos\theta
= \lVert u \rVert^2 + \lVert v \rVert^2 - 2\,u \cdot v
\quad\Longrightarrow\quad \cos\theta = \frac{u \cdot v}{\lVert u \rVert\,\lVert v \rVert} .$$

**Projection.** The squared distance from \(y\) to \(c\,a\) is a quadratic in \(c\):
\(\lVert y - ca \rVert^2 = y \cdot y - 2c\,(a \cdot y) + c^2\,(a \cdot a)\). Setting its derivative to zero,

$$c = \frac{a \cdot y}{a \cdot a}, \qquad p = c\,a, \qquad e = y - p, \qquad a \cdot e = a \cdot y - c\,(a \cdot a) = 0 .$$

So \(y = p + e\) splits \(y\) into a part along \(a\) and a part perpendicular to it, and
\(\lVert y \rVert^2 = \lVert p \rVert^2 + \lVert e \rVert^2\) (Pythagoras).

**Correlation is a cosine.** Projecting a series \(x\) onto the vector of ones gives \(\bar x\) in every slot, so
the orthogonal part \(\tilde x = x - \bar x \mathbf{1}\) is the demeaned series. The sample correlation of \(x\)
and \(y\) is \(\tilde x \cdot \tilde y / (\lVert \tilde x \rVert \lVert \tilde y \rVert)\): the factors of
\(1/(n-1)\) cancel, leaving exactly the cosine of the angle between the demeaned vectors. And \(c\) above is the
slope of a regression of \(y\) on \(a\) with no intercept.

### Sanity checks
- Cauchy-Schwarz: \(|u \cdot v| \le \lVert u \rVert\lVert v \rVert\), so a cosine (and a correlation) always
  lies in \([-1, 1]\).
- \(\lVert p \rVert = \lVert y \rVert\,|\cos\theta|\): the projection is the shadow of \(y\) on the line.
- Scaling \(a\) changes nothing: the projection depends on the line, not on the vector chosen to describe it.
- Two random directions in \(n\) dimensions have a cosine of typical size \(1/\sqrt{n}\): about 0.1 for
  \(n = 100\). In high dimensions nearly everything is nearly orthogonal.

### Usual mistakes
- Dividing by \(\lVert a \rVert\) instead of \(a \cdot a\) in the projection (only right when \(a\) has length 1).
- Calling the cosine of two raw series their correlation. Two price series that are both positive have a cosine
  near 1 whatever their co-movement; demean first.
- Dividing by zero for the zero vector.

### Follow-ups an interviewer asks next
- Prove Cauchy-Schwarz. (\(\lVert y - ca \rVert^2 \ge 0\) at the best \(c\) reads
  \(y \cdot y - (a \cdot y)^2/(a \cdot a) \ge 0\).)
- Which matrix sends \(y\) to its projection onto \(a\)? (\(aa^\top / a^\top a\): symmetric, rank one, and equal
  to its own square.)
- What is the "angle" between two portfolios \(w_1, w_2\) in risk terms? (Use the inner product
  \(w_1^\top \Sigma w_2\): the cosine is then the correlation of their returns.)
- R-squared of a regression through the origin on one regressor? (\(\cos^2\theta\) between \(y\) and \(a\).)
