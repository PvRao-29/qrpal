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

**Martingales.** \(M_n\) is a martingale if \(E[M_{n+1} \mid \text{history}] = M_n\): a fair game. The optional
stopping theorem says \(E[M_\tau] = M_0\) for a stopping time \(\tau\), provided the game cannot run away (bounded
increments and \(E[\tau] < \infty\) is enough). For a fair \(\pm 1\) walk \(S_n\):

- \(S_n\) is a martingale, which gives hitting **probabilities**;
- \(S_n^2 - n\) is a martingale, which gives expected **durations**.

Start at \(i\), stop at \(0\) or \(N\). From the first: \(i = N \cdot P(\text{hit } N)\), so \(P = i/N\). From the
second: \(i^2 = E[S_\tau^2] - E[\tau] = N^2 \cdot \tfrac{i}{N} - E[\tau]\), so \(E[\tau] = i(N - i)\). For a biased
walk (up with probability \(p\), down with \(q\)), \((q/p)^{S_n}\) is the martingale to use.

## The moves
1. **Choose the state**: the least information that makes the future independent of the past (current streak,
   current residue, how much of the pattern is matched).
2. **Merge states by symmetry** before writing equations.
3. **One equation per state**: "probability of A before B" has boundary values 0 and 1; "expected time" adds 1
   per step.
4. **Check a limit**: \(p = 1\), a one-sided die, a start next to the boundary.
5. **If the answer is suspiciously clean** (\(n\), \(ab\), \(i/N\)), look for the martingale or the stationary
   distribution that explains it.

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

## Reading plan
1. Zhou, ch. 5.1 (Markov chain): the introduction, then Gambler's ruin problem, Dice question, Coin triplets.
2. Conroy, Appendix D (Markov chain facts), then problems 2, 3 and 7.
3. Zhou, ch. 5.2 (Martingale and random walk): Drunk man, Ticket line, Coin sequence.
4. Mosteller, problems 35–37 (the cliff-hanger, gambler's ruin, bold play vs. cautious play).
5. Bester, question 38: the same random walk solved by recursion and by optional stopping, side by side.

Then work the problems in order, and run this topic's drills until the level-3 cards stop surprising you.
