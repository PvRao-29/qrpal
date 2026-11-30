### The idea
A difference quotient makes two errors that pull in opposite directions. Truncation (the Taylor terms you ignored)
grows with \(h\); rounding (the noise in \(f(x \pm h)\), divided by \(h\)) grows as \(h\) shrinks. Minimising their
sum gives a step that depends on the machine precision **and** on the size of the function's derivatives.

### Derivation
**Forward.** \(f(x + h) = f(x) + h f'(x) + \tfrac{h^2}{2} f''(\xi)\), so the quotient is off by \(\tfrac{h}{2}M\).
Each of the two evaluations is off by up to \(\varepsilon F\), so the numerator carries \(2\varepsilon F\) and
the quotient \(2\varepsilon F / h\):

$$E(h) = \frac{M h}{2} + \frac{2\varepsilon F}{h}, \qquad h^\* = 2\sqrt{\frac{\varepsilon F}{M}}, \qquad
E^\* = 2\sqrt{\varepsilon F M}.$$

**Central.** The even Taylor terms cancel: \(f(x+h) - f(x-h) = 2h f'(x) + \tfrac{h^3}{3} f'''(\xi)\), so the
truncation error is \(\tfrac{h^2}{6}M\); the rounding error is \(2\varepsilon F / 2h = \varepsilon F / h\):

$$E(h) = \frac{M h^2}{6} + \frac{\varepsilon F}{h}, \qquad h^\* = \left(\frac{3\varepsilon F}{M}\right)^{1/3},
\qquad E^\* = \frac{3}{2}\,\frac{\varepsilon F}{h^\*}.$$

At the optimum the forward scheme's two terms are equal; the central scheme's truncation term is half its
rounding term.

**The step actually taken.** \(x + h\) is rounded, so the true step is \((x + h) - (x - h)\), not \(2h\). The
difference is up to \(u|x|\) against a step of \(2h\): a relative error \(u|x|/h\), which is \(10^{-9}\) for
\(x = 1000\) and \(h \approx 10^{-5}\). Divide by the step taken (or choose \(h\) so that \(x + h\) is exact).

### Sanity checks
- With \(F \approx M\) and \(\varepsilon = 1.1 \times 10^{-16}\): forward \(h^\* \approx 2 \times 10^{-8}\),
  error \(2 \times 10^{-8}\) (8 digits); central \(h^\* \approx 7 \times 10^{-6}\), error \(\approx 2 \times
  10^{-11}\) (about 11 digits).
- If \(f\) is only accurate to \(10^{-8}\) (a Monte Carlo price, an iterative solver), central differences deliver
  only about 5 digits at \(h \approx 10^{-3}\): bump the noise down first, or use common random numbers.
- For \(\log\) at \(x = 10^{-3}\) the third derivative is \(2 \times 10^9\), and the right step is \(10^{-8}\);
  a "safe" \(h = 10^{-5}\) gives 5 digits, and \(h = 10^{-3}\) steps out of the domain.

### Usual mistakes
- \(h = 10^{-15}\) because "smaller is more accurate": the answer is pure noise.
- \(h\) relative to \(x\) only (\(h = 10^{-6}|x|\)): it ignores how fast \(f\) curves. For \(e^x\) at \(x = 20\)
  it is far too large.
- Using the forward formula's \(\sqrt\varepsilon\) step for a central difference, or the other way round.
- Dividing by \(2h\) instead of the step actually taken when \(|x|\) is large.
- Evaluating \(\varepsilon F / M\) before taking the root: with \(F = 10^{-300}\) it underflows to a subnormal or
  zero, although \(h^\*\) is an ordinary number. Take each factor's root separately.

### Follow-ups an interviewer asks next
- Can you beat \(\varepsilon^{2/3}\)? (Richardson extrapolation on central differences cancels the \(h^2\) term
  and allows a larger \(h\); the complex step \(\operatorname{Im} f(x + ih)/h\) has no subtraction at all and works
  with \(h = 10^{-20}\) for analytic \(f\).)
- Second derivative? (\((f(x+h) - 2f(x) + f(x-h))/h^2\): truncation \(\tfrac{h^2}{12}|f^{(4)}|\), rounding
  \(4\varepsilon F/h^2\), so \(h^\* \propto \varepsilon^{1/4}\) and only about 8 digits.)
- A gradient in 100 dimensions? (Forward differences cost 101 evaluations, central 200; automatic differentiation
  gives exact gradients for a few times the cost of one evaluation.)
