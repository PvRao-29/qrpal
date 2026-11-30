### The idea
OLS of \(y\) on \(x\) minimises vertical distances: it assumes \(x\) is measured without error. When both prices are
noisy, noise in \(x\) biases the slope toward zero (attenuation), and the reversed regression is biased the other
way. Total least squares minimises perpendicular distances and treats the two legs symmetrically: its line points
along the direction in which the cloud of points is widest, the first principal component.

### Derivation
For the line through the means with slope \(b\), the squared perpendicular distance of a centred point
\((\tilde x, \tilde y)\) is \((\tilde y - b\tilde x)^2/(1 + b^2)\). Minimise

$$f(b) = \frac{S_{yy} - 2bS_{xy} + b^2S_{xx}}{1 + b^2}.$$

Setting \(f'(b) = 0\) gives \(S_{xy}b^2 + (S_{xx} - S_{yy})b - S_{xy} = 0\). The roots multiply to \(-1\) (the best and
the worst directions are perpendicular); the minimiser has the sign of \(S_{xy}\):

$$b_{TLS} = \frac{D + \sqrt{D^2 + 4S_{xy}^2}}{2S_{xy}} = \frac{2S_{xy}}{\sqrt{D^2 + 4S_{xy}^2} - D}, \qquad D = S_{yy} - S_{xx}.$$

Equivalently \((1, b)\) is the eigenvector of \(\begin{pmatrix} S_{xx} & S_{xy} \\ S_{xy} & S_{yy}\end{pmatrix}\) with the
larger eigenvalue. Use the first form when \(D \ge 0\) and the second when \(D < 0\): otherwise the numerator is a
difference of two nearly equal numbers.

**Standardised.** On z-scores, \(S_{xx} = S_{yy}\), so \(D = 0\) and \(b = \operatorname{sign}(\rho)\). Back in original
units that is \(\operatorname{sign}(S_{xy})\sqrt{S_{yy}/S_{xx}}\): the reduced major axis, the geometric mean of
\(S_{xy}/S_{xx}\) and \(S_{yy}/S_{xy}\).

### Sanity checks
- Example: \(D = 6\), \(\sqrt{36 + 64} = 10\), \(b = 16/8 = 2\). OLS 0.4, reversed 4, RMA \(\sqrt{1.6} = 1.26\).
- Perfect line: all four slopes agree.
- \(|b_{OLS}| \le |b_{TLS}| \le |1/b_{x\text{ on }y}|\), and \(b_{TLS}(x, y) = 1/b_{TLS}(y, x)\).
- With correlation 0.3 the two OLS slopes differ by a factor \(1/\rho^2 \approx 11\): the "hedge ratio" is mostly a
  choice of method.

### Usual mistakes
- Inverting the OLS slope of \(y\) on \(x\) and calling it the hedge of \(x\) with \(y\).
- Taking the wrong root of the quadratic (the one with the opposite sign is the worst direction, not the best).
- Ignoring units: TLS on prices in dollars and in cents gives different lines, unless you standardise first.
- The textbook closed form losing all its digits when \(S_{xx} \gg S_{yy}\).

### Follow-ups an interviewer asks next
- *When is OLS the right choice?* When you care about the variance of \(y - bx\) for \(y\) given \(x\), which is the
  minimum-variance hedge: OLS minimises exactly that.
- *What does Deming regression add?* A known ratio \(\delta\) of the noise variances; TLS is \(\delta = 1\).
- *How does this relate to Johansen?* Both look for the combination of the legs with special variance
  properties, but Johansen picks the most mean-reverting combination, not the widest direction.
