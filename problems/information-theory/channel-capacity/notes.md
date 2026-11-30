### The idea
Capacity is a concave maximisation of \(I(X;Y)\) over input distributions. Its optimality condition is clean: every
input that is used must be equally informative, \(D\big(W(\cdot\mid x)\,\|\,q^*\big) = C\), and an unused input can only
be less informative. Blahut-Arimoto reweights inputs by \(e^{D_x}\), pushing mass toward the inputs that currently
stand out from the average output, and the same \(D_x\) give a certificate of how far you are from the optimum.

### Derivation
**BSC.** \(H(Y\mid X) = H_2(\varepsilon)\) for every input distribution, and \(H(Y) \le 1\) with equality when \(Y\) is uniform,
which a uniform input achieves. So \(C = 1 - H_2(\varepsilon)\). At \(\varepsilon = 1\) the receiver just flips every bit.

**KKT.** Maximise \(I(r) = \sum_x r(x) D(W_x\,\|\,q_r)\) over the simplex. \(\partial I/\partial r(x) = D(W_x\,\|\,q) - \log e\), so at
the optimum \(D(W_x\,\|\,q^*) = C\) for \(r^*(x) > 0\) and \(\le C\) otherwise.

**Bounds.** For any \(r\) with output \(q\): \(C \le \max_x D(W_x\,\|\,q)\), because
\(C = \max_r \min_{q'} \sum_x r(x) D(W_x\,\|\,q')\) and choosing \(q' = q\) bounds the inner minimum. And
\(\ln \sum_x r(x)e^{D_x} \le C\) (in nats): it is the value of the alternating-maximisation objective after one update,
which never exceeds \(C\). Stop when \(\max_x D_x - \ln\sum_x r(x)e^{D_x} < \text{tol}\).

**The iteration.** \(I(r) = \max_{\phi} \sum_{x,y} r(x)W(y\mid x)\ln\frac{\phi(x\mid y)}{r(x)}\) over backward channels \(\phi\), attained
at the posterior \(\phi(x\mid y) \propto r(x)W(y\mid x)\). Maximising over \(r\) with \(\phi\) fixed gives
\(r(x) \propto \exp\sum_y W(y\mid x)\ln\phi(x\mid y)\), which is the update above. Each step increases \(I\).

### Sanity checks
- \(\varepsilon = 0.11\) gives \(C \approx 0.5\): half a bit per use.
- Erasure channel: \(C = 1 - \alpha\) (you lose exactly the erased fraction, and the sender need not know which).
- Z channel with \(p = 1/2\): \(C = \log_2(5/4) = 0.3219\), at \(P(X = 1) = 2/5\); the uniform input gets 0.3113.
- An input whose row is a mixture of other rows is never needed: its \(D_x\) is at most the average of theirs.
- \(C \le \log_2\min(|X|, |Y|)\), and \(C = 0\) iff all rows are equal.

### Usual mistakes
- Stopping when \(r\) stops changing: convergence can be slow, and a small step does not mean a small error. Use the
  bracket.
- Taking the uniform input as optimal for an asymmetric channel.
- \(\log 0\) when an output has zero probability under some input: those terms are 0.
- Mixing nats (inside the iteration) and bits (the answer).

### Follow-ups an interviewer asks next
- *What is the capacity of \(Y = X + N\) with Gaussian noise and power limit \(P\)?* \(\tfrac12\log_2(1 + P/N)\).
- *How fast does Blahut-Arimoto converge?* Geometrically in well-behaved cases, but it can be slow when the
  optimum sits on the boundary of the simplex with near-ties among the \(D_x\); accelerated variants exist.
- *Where does this show up outside communications?* The same alternating scheme computes rate-distortion
  functions, and the KKT condition is the horse-race condition again: mass goes where the log return is highest.
