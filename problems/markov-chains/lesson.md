## Why this matters
Most "how long until…" and "who gets there first…" questions are a small Markov chain in disguise. On a research
desk the same machinery sits under regime models, queue and order-book models, and any strategy whose next action
depends on a state you carry forward. The skill is not memorising answers such as 42. It is choosing the right
state, writing one equation per state, and knowing when a martingale gives the answer in two lines.

## From zero

**State and the Markov property.** A process \(X_0, X_1, \dots\) is a Markov chain if the next step depends on the
past only through where you are now: \(P(X_{n+1} = j \mid X_n = i, \text{history}) = P_{ij}\). The numbers
\(P_{ij}\) form the transition matrix \(P\): every entry is non-negative and every row sums to 1. Probabilities
\(n\) steps ahead are the entries of \(P^n\).

**Distributions move by \(P\).** Write the distribution of \(X_n\) as a row vector \(\mu_n\), with
\(\mu_n(i) = P(X_n = i)\). To be in \(j\) after the next step you must be somewhere now and then step to \(j\), so
\(\mu_{n+1}(j) = \sum_i \mu_n(i) P_{ij}\). In matrix form \(\mu_{n+1} = \mu_n P\) and \(\mu_n = \mu_0 P^n\). Example:
with \(P = \begin{pmatrix} 0.8 & 0.2 \\ 0.4 & 0.6 \end{pmatrix}\) and a start in state 0, \(\mu_1 = (0.8, 0.2)\) and
\(\mu_2 = (0.8 \cdot 0.8 + 0.2 \cdot 0.4,\ 0.8 \cdot 0.2 + 0.2 \cdot 0.6) = (0.72, 0.28)\). One row of \(P^n\) never
needs the whole matrix: push the start vector forward \(n\) times, at \(m^2\) work per step for \(m\)
states.

**First-step analysis.** This is the main tool. To find an expected time or a hitting probability, condition on
the first step. Example: flips of a fair coin until two heads in a row. Let \(E_0\) be the expected flips from
scratch and \(E_H\) the expected further flips when the last flip was a head.

$$E_0 = 1 + \tfrac12 E_H + \tfrac12 E_0, \qquad E_H = 1 + \tfrac12 \cdot 0 + \tfrac12 E_0 \quad\Longrightarrow\quad E_0 = 6.$$

Two unknowns, two linear equations. Every problem in this topic is a bigger version of that.

**Absorbing chains.** If some states are absorbing (once in, you stay), order the states so that
\(P = \begin{pmatrix} Q & R \\ 0 & I \end{pmatrix}\), where \(Q\) moves between transient states. The fundamental
matrix \(N = (I - Q)^{-1}\) has entry \(N_{ij}\) = expected number of visits to \(j\) starting from \(i\). Its row
sums are the expected times to absorption, and \(NR\) gives the probability of ending in each absorbing state.
First-step analysis is just solving \((I - Q)x = b\) by hand.

**Stationary distributions.** A row vector \(\pi\) with \(\pi P = \pi\) and \(\sum_i \pi_i = 1\). For an
irreducible chain it is unique, \(\pi_i\) is the long-run fraction of time spent in \(i\), and the mean time to
return to \(i\) is \(1/\pi_i\). For a random walk on an undirected graph, \(\pi_i\) is proportional to the degree
of \(i\).

**Convergence.** If the chain is irreducible and **aperiodic** (no forced rhythm; one state with a self-loop is
enough), then \(\mu_n \to \pi\) from any start. The distance is measured in total variation,
\(d(n) = \tfrac12 \sum_j |\mu_n(j) - \pi_j|\), which is the largest error you can make in the probability of any
event. The approach is geometric, at a rate set by the eigenvalues of \(P\) other than 1: the error shrinks
roughly like \(|\lambda_2|^n\), where \(\lambda_2\) is the largest of them in absolute value. In the example
above the eigenvalues are 1 and 0.4, so the error shrinks by a factor of 0.4 every step. A chain with a
bottleneck has \(|\lambda_2|\) very close to 1 and takes a long time to forget where it started.

**Martingales.** \(M_n\) is a martingale if \(E[M_{n+1} \mid \text{history}] = M_n\): a fair game. The optional
stopping theorem says \(E[M_\tau] = M_0\) for a stopping time \(\tau\), provided the game cannot run away (bounded
increments and \(E[\tau] < \infty\) is enough). For a fair \(\pm 1\) walk \(S_n\):

- \(S_n\) is a martingale, which gives hitting **probabilities**;
- \(S_n^2 - n\) is a martingale, which gives expected **durations**.

Start at \(i\), stop at \(0\) or \(N\). From the first: \(i = N \cdot P(\text{hit } N)\), so \(P = i/N\). From the
second: \(i^2 = E[S_\tau^2] - E[\tau] = N^2 \cdot \tfrac{i}{N} - E[\tau]\), so \(E[\tau] = i(N - i)\). For a biased
walk (up with probability \(p\), down with \(q\)), \((q/p)^{S_n}\) is the martingale to use.

**Where martingales come from.** If the steps are independent copies of \(X\) with \(\varphi(\theta) = E[e^{\theta X}]\),
then \(e^{\theta S_n}/\varphi(\theta)^n\) is a martingale for every \(\theta\). Choosing the \(\theta \ne 0\) with
\(\varphi(\theta) = 1\) gives \((q/p)^{S_n}\). Expanding in powers of \(\theta\) and keeping one coefficient at a time
gives \(S_n - n\mu\), then \((S_n - n\mu)^2 - n\sigma^2\) (with \(\mu\), \(\sigma^2\) the mean and variance of a step),
then martingales of higher degree.

## The moves
1. **Choose the state**: the least information that makes the future independent of the past (current streak,
   current residue, how much of the pattern is matched).
2. **Merge states by symmetry** before writing equations.
3. **One equation per state**: "probability of A before B" has boundary values 0 and 1; "expected time" adds 1
   per step. A step that leaves you where you were only adds a multiple of the unknown to its own equation.
4. **Check a limit**: \(p = 1\), a one-sided die, a start next to the boundary.
5. **If the answer is suspiciously clean** (\(n\), \(ab\), \(i/N\)), look for the martingale or the stationary
   distribution that explains it.
6. **Break a long trip into stages**: the time to get from 0 to \(n\) is the sum of the times to get from \(k\) to
   \(k + 1\), and each stage has a small first-step equation of its own.

## Worked example
A fair walk starts at 0 and stops on reaching \(+a\) or \(-b\). By the first martingale,
\(0 = a\,p - b\,(1 - p)\), so \(p = b/(a+b)\). By the second,
\(E[\tau] = E[S_\tau^2] = a^2 \tfrac{b}{a+b} + b^2 \tfrac{a}{a+b} = ab\). No linear system needed; the first-step
equations would give the same thing in a page.

## Common traps
- **Partial progress.** When a pattern fails you rarely fall back to nothing: after HT the T is useless for HH but
  a failed attempt at THH may still leave a useful T.
- **Mean gap versus first wait.** A pattern of probability \(q\) occurs once per \(1/q\) trials on average, but
  self-overlapping patterns clump, so their first appearance takes longer.
- **Optional stopping without its conditions.** "Stop when the fair walk first hits +1" gives \(E[S_\tau] = 1 \ne 0\):
  the walk is unbounded below and \(E[\tau] = \infty\).
- **Stationary is not the same as convergent.** A periodic chain has a stationary distribution but \(P^n\) does not
  settle down.
- **Long is not the same as mixed.** What matters is \(n\) times the gap \(1 - |\lambda_2|\), not \(n\): a chain
  that leaves a state with probability \(10^{-6}\) per step still remembers its start after \(10^5\) steps.

## Reading plan
1. Zhou, ch. 5.1 (Markov chain): the introduction, then Gambler's ruin problem, Dice question, Coin triplets.
2. Conroy, Appendix D (Markov chain facts), then problems 2, 3 and 7.
3. Kolter & Do, Linear Algebra Review, §2.2 (Matrix-Vector Products) and §3.12 (Eigenvalues and Eigenvectors):
   what \(\mu P\) computes, and why the trace and the determinant pin down the eigenvalues of a small chain.
4. Zhou, ch. 5.2 (Martingale and random walk): Drunk man, Ticket line, Coin sequence.
5. Mosteller, problems 35–37 (the cliff-hanger, gambler's ruin, bold play vs. cautious play).
6. Bester, question 38: the same random walk solved by recursion and by optional stopping, side by side.

Then work the problems in order, and run this topic's drills until the level-3 cards stop surprising you.
