### The idea
All that matters about the past is how many dice are still alive; the score already banked is just added on.
From \(n\) live dice a throw either scores and leaves you at \(n\) (a copy of the same problem) or kills some
dice and moves you to a smaller \(n\). So solve for one die, then two, and so on, each time solving a
one-line equation in which the unknown appears on both sides.

### Derivation
A die survives a throw with probability \(q\) (\(\tfrac46\) in the usual game), and a surviving die shows the
average of the safe faces, \(a\) (here \(\tfrac{1+3+4+6}{4} = 3.5\)). The number of survivors of \(n\) dice is
binomial:

$$P_{n,j} = \binom{n}{j} q^j (1-q)^{n-j}.$$

Let \(E_n\) be the expected score still to come with \(n\) live dice, \(E_0 = 0\). With probability \(q^n\) the
throw is clean: it scores \(na\) on average and you face \(E_n\) again. Otherwise \(j < n\) dice survive, nothing
is scored and you face \(E_j\):

$$E_n = q^n\,(na + E_n) + \sum_{j=1}^{n-1} P_{n,j}\,E_j
\quad\Longrightarrow\quad
E_n = \frac{n\,a\,q^n + \sum_{j=1}^{n-1} P_{n,j}\,E_j}{1 - q^n}.$$

One die: \(E_1 = \frac{aq}{1-q}\), which is (sum of the safe faces) / (number of deadly faces) \(= \tfrac{14}{2} = 7\).
Two dice: \(E_2 = \frac{7 \cdot \frac49 + \frac49 \cdot 7}{1 - \frac49} = \frac{56}{5}\).

### Sanity checks
- \(E = 7,\ \tfrac{56}{5},\ \tfrac{1302}{95},\ \tfrac{3752}{247},\ \tfrac{837242}{52117} \approx 16.06\) for one to
  five dice. Each extra die adds less: 4.2, 2.5, 1.5, 0.87, 0.51.
- Ten dice give 17.20 and a hundred give 17.26. With many dice a clean throw has probability
  \((\tfrac23)^n\), which is tiny, so big hands almost never score: the points are earned once the hand has
  shrunk to a few dice, and by then the starting number is forgotten.
- One die by Wald: 3 throws on average, 2 of them scoring 3.5 each.

### Usual mistakes
- Answering \(7n\). Dice do not score separately: a throw counts only if **every** die is safe at once.
- Leaving out the self-reference, i.e. treating a clean throw as the end of the state.
- In the follow-up, using the mean of all faces \(\tfrac{s+1}{2}\) for a surviving die. It is the mean of the
  safe faces; in the usual game the two happen to agree because \(2 + 5 = 7\).

### Follow-ups an interviewer asks next
- Probability of scoring 0 with five dice? (Same chain, counting only throws with a death:
  \(\tfrac{978853}{4782969} \approx 0.205\).)
- Expected number of throws? (\(T_n = \big(1 + \sum_{j=1}^{n-1} P_{n,j} T_j\big) / (1 - q^n)\): 3 for one die, about 6.13 for five.)
- Is more dice always better? (No. \(E_n\) peaks at 39 dice, about 17.2641244, and then wobbles in the eighth
  decimal; 40 dice are worth very slightly less.)
