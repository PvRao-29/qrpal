## Why this matters
Information theory gives a researcher units for things that are otherwise vague: how much a signal knows about the
next return, how wrong a model is, how much an edge is worth when it compounds. Relative entropy is the cost of a
wrong model in log-likelihood and in growth rate; mutual information is dependence that correlation misses; and
the estimators of both are biased in ways that manufacture signals out of noise if you are not careful.

## From zero

**Surprise and entropy.** An outcome of probability \(p\) carries \(-\log_2 p\) bits of surprise: a fair coin flip is
1 bit, a fair die roll 2.585 bits, an event of probability 1/1024 ten bits. **Entropy** is the average surprise,
\(H(X) = -\sum_x p(x)\log_2 p(x)\), with \(0 \log 0 = 0\) (impossible outcomes do not count). It is 0 for a certain
outcome and at most \(\log_2 m\) on \(m\) outcomes, reached only by the uniform distribution. Example: \(p = (1/2, 1/4, 1/4)\)
has \(H = 1.5\) bits. With natural logarithms the unit is the **nat**; 1 nat = 1.4427 bits.

**Joint and conditional entropy.** \(H(X, Y)\) is the entropy of the pair; \(H(Y \mid X) = \sum_x p(x)\,H(Y \mid X = x)\) is
the average uncertainty left in \(Y\) once \(X\) is known. The **chain rule** \(H(X, Y) = H(X) + H(Y \mid X)\) says
uncertainty adds up when revealed in stages.

**Relative entropy.** \(D(p\,\|\,q) = \sum_x p(x)\log\frac{p(x)}{q(x)} = E_p\big[\log p(X) - \log q(X)\big]\): the expected
log-likelihood ratio per observation in favour of \(p\) when \(p\) is true. **Gibbs' inequality**: \(D \ge 0\), with
equality iff \(p = q\). Proof in one line: \(-D = E_p[\log(q/p)] \le \log E_p[q/p] \le \log 1 = 0\) by Jensen. It is
asymmetric, and infinite if \(q\) gives probability 0 to something \(p\) allows. For densities, replace sums by
integrals.

**Mutual information.** \(I(X;Y) = D\big(p(x,y)\,\|\,p(x)p(y)\big) = H(Y) - H(Y \mid X)\): how far the joint is from
independence, or how much knowing \(X\) reduces the uncertainty about \(Y\). It is symmetric, nonnegative and zero
iff \(X\) and \(Y\) are independent. Unlike correlation it sees any kind of dependence: for \(X\) uniform on
\(\{-1, 0, 1\}\) and \(Y = X^2\), the correlation is 0 but \(I = H(Y) = 0.918\) bits. The conditional version
\(I(X;Y \mid Z) = H(Y \mid Z) - H(Y \mid X, Z)\) is what \(X\) adds once \(Z\) is known.

**Data processing.** If \(Z\) is computed from \(Y\) (with or without extra noise) then \(I(X;Z) \le I(X;Y)\). Binning,
smoothing or summarising a signal can only lose information about the target; it can make it easier to use.

**Continuous variables.** The differential entropy \(h(X) = -\int f\ln f\) can be negative and changes under
rescaling, but differences such as \(I\) and \(D\) are invariant to invertible transformations. For a normal
variable \(h = \tfrac12\ln(2\pi e\sigma^2)\).

**Codes.** A prefix code (no codeword is the start of another) with lengths \(\ell_i\) exists iff
\(\sum_i 2^{-\ell_i} \le 1\) (Kraft's inequality). Entropy is the floor on the average length of any lossless code, so
"bits of information" and "bits of storage" are the same unit.

**Channels.** A channel is a conditional distribution \(W(y \mid x)\) from inputs to outputs; a market data feed with
errors, or a signal observed through noise, is one. How much it can carry depends on how you use its inputs, and
the best you can do is its capacity.

**Estimation.** Plugging empirical frequencies into these formulas gives estimates that are biased, because
entropy is a concave function of the probabilities. The bias is of order (number of cells)/(sample size), which is
large exactly when tables are big and data are few.

## The moves
1. **Write it as an expected log ratio.** Most quantities here are \(E[\log(\text{one distribution}/\text{another})]\).
   Once it is in that form, Gibbs' inequality gives the sign and the equality case.
2. **Split a log of a product into a sum.** Log wealth, log likelihood and code length all turn products into
   sums. Then separate what you control from what you do not, and recognise the part you control as a
   divergence.
3. **Use the chain rule and the entropy identities.** Write mutual and conditional information as combinations of
   joint entropies of the same distribution; it is easier to compute and to check.
4. **Optimise over distributions with multipliers.** Objectives such as entropy and expected log are concave and
   constraints are linear, so a stationary point of the Lagrangian is the unique optimum. On the simplex, coordinates
   at zero satisfy an inequality instead (KKT): decide which are active.
5. **Reduce with linearity.** An expectation of a sum of per-cell terms needs only each cell's marginal
   distribution, not the joint.
6. **Know the Gaussian shortcut.** For jointly normal variables every information quantity is a function of
   variances and determinants.
7. **Work in logs and keep small quantities small.** `log1p`, `expm1`, shifting exponents by their maximum, and
   writing a near-zero divergence as a sum of second-order terms, not a difference of two large numbers.
8. **Ask what the null looks like.** A measured information is only meaningful against its value under
   independence at the same sample size.

## Worked example
*Is this die loaded?* A loaded die shows six with probability 1/2 and each other face with probability 1/10. How
quickly can rolls tell it apart from a fair die?

Each roll adds \(\ln\frac{p(\text{roll})}{q(\text{roll})}\) to the log-likelihood ratio of "loaded" (\(p\)) against "fair"
(\(q = 1/6\) each). If the die is loaded, the expected increment is
$$D(p\,\|\,q) = \tfrac12\ln\frac{1/2}{1/6} + 5 \cdot \tfrac1{10}\ln\frac{1/10}{1/6} = \tfrac12\ln 3 + \tfrac12\ln 0.6 = \tfrac12\ln 1.8 = 0.294 \text{ nats}.$$
If it is fair, the ratio drifts the other way at
$$D(q\,\|\,p) = \tfrac16\ln\frac{1/6}{1/2} + \tfrac56\ln\frac{1/6}{1/10} = -0.183 + 0.426 = 0.243 \text{ nats per roll}.$$
To reach 100-to-1 odds (\(\ln 100 = 4.6\) nats) takes about \(4.6/0.294 \approx 16\) rolls of the loaded die but
\(4.6/0.243 \approx 19\) rolls of a fair one. The two directions differ because a six is very informative when it
comes up and the other faces are only mildly informative: KL is not a distance, and the right direction is set by
which hypothesis generates the data.

## Common traps
- Mixing bits and nats, or reporting one when the other was asked.
- Treating \(D(p\,\|\,q)\) as symmetric or as a metric.
- Forgetting \(0\log 0 = 0\), or forgetting that \(p\log(p/0)\) is infinite: a model that assigns probability 0 to
  something that happens is infinitely wrong under log loss.
- Reading a positive plug-in mutual information as evidence of dependence. Compare it with its value under
  independence at the same sample size.
- Computing a small divergence as the difference of two nearly equal entropies or growth rates.
- Assuming that zero correlation means no information, or that the Gaussian formulas apply to non-Gaussian data.
- Off-by-one alignment when measuring how one series predicts another.

## Reading plan
1. This lesson, then the topic notes for the identities to know cold.
2. Max Dama on Automated Trading, §6.1 (Single Strategy Allocation) and §6.5 (Kelly and Markowitz): the growth-rate
   view of betting, which the horse-race problems extend to many outcomes.
3. If you have not done it yet, the `backtesting/kelly` problem: the single-bet case.
4. The standard textbook for everything here is Cover and Thomas, *Elements of Information Theory*. It is not in
   the reading list, so no sections are cited; use its chapters on entropy, data compression, gambling, channel
   capacity and maximum entropy as reference.
5. Then work the problems in order: the Easy ones are definitions put to work, the Medium ones are the classic
   optimisation results, and the Hard ones are about estimating information from finite data.
