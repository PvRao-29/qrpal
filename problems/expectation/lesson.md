## Why this matters
Expected value is the unit a research desk thinks in: a signal is a conditional expectation of a return, and
the mean P&L of a book is the sum of the means of its positions, however correlated they are. Counts (fills,
limit breaches, false discoveries among a hundred tested signals) are sums of indicators, so their means are
sums of probabilities. And every decision with an option to wait (work the order or cross the spread, keep
searching or ship the model you have) is an optimal stopping problem, solved by the same backward induction as
the dice games here. Dice and cards are simply the cleanest place to practise.

## From zero

**Expected value.** For a random quantity \(X\) with values \(x_1, x_2, \dots\),
\(E[X] = \sum_i x_i\,P(X = x_i)\): the probability-weighted average, and the long-run average over many
independent repetitions. One roll of a fair die: \(\tfrac16(1 + 2 + \dots + 6) = 3.5\).

**Linearity.** \(E[aX + bY] = a\,E[X] + b\,E[Y]\) for **any** \(X\) and \(Y\), independent or not. Two dice
average 7. It turns one hard question about a sum into many easy questions about its pieces.

**Indicators.** The indicator \(I_A\) is 1 if the event \(A\) happens and 0 otherwise, so \(E[I_A] = P(A)\). Any
count is a sum of indicators, so its mean is a sum of probabilities, and you never need its distribution.
Example: \(n\) people each take a hat at random from the pile of their hats. Person \(i\) gets their own with
probability \(\tfrac1n\), so the expected number of matches is \(n \cdot \tfrac1n = 1\) for every \(n\), even
though the indicators are dependent. Example: in a shuffled deck, each of the 48 non-aces is equally likely to
fall in any of the five gaps around the four aces, so it precedes all of them with probability \(\tfrac15\). On
average \(\tfrac{48}{5} = 9.6\) cards come before the first ace, which therefore sits at position 10.6.

**Conditioning.** Split into cases and average the case answers:
\(E[X] = \sum_i P(A_i)\,E[X \mid A_i]\). Roll a die, then flip that many coins: the expected number of heads is
\(\sum_n \tfrac16 \cdot \tfrac n2 = 1.75\).

**The distribution of a sum.** Conditioning also gives the whole distribution of a sum of independent pieces.
Split on the first one: \(P(X + Y = t) = \sum_x P(X = x)\,P(Y = t - x)\), a *convolution*. Two dice total 4
with probability \(\tfrac{3}{36}\) (1+3, 2+2, 3+1). Spread is measured by the variance,
\(\mathrm{Var}(X) = E[X^2] - E[X]^2\); a coin flip scored 0 or 1 has variance \(\tfrac12 - \tfrac14 = \tfrac14\).
Means always add, and for **independent** terms variances add too, so 100 flips have variance 25 and standard
deviation 5.

**Geometric waits.** Repeat a trial that succeeds with probability \(p\) until the first success, and let \(E\)
be the expected number of trials. One trial is always made, and after a failure you face exactly the problem you
started with:

$$E = 1 + (1-p)\,E \quad\Longrightarrow\quad E = \frac1p.$$

Six rolls on average to see a six. Waits made one after another add up: to see two different faces of a die
you need one roll, then a wait with \(p = \tfrac56\), so \(1 + \tfrac65 = 2.2\) rolls.

Spotting a copy of the problem inside itself is a general trick. If a round is worth \(a\) on average and with
probability \(b\) puts you back at the start, then \(x = a + b\,x\) and \(x = \frac{a}{1-b}\).

**Races.** Repeat a trial that ends in \(A\) with probability \(a\), in \(B\) with probability \(c\), and otherwise
settles nothing. Then \(x = P(A \text{ first})\) satisfies \(x = a + (1-a-c)\,x\), so

$$P(A \text{ first}) = \frac{a}{a+c}.$$

The unsettled trials are do-overs and drop out. If a day is rainy with probability 0.2, sunny with probability
0.3 and overcast otherwise, the first day that is not overcast is rainy with probability \(0.2 / 0.5 = 0.4\).

**Tail sums.** For a count \(T \ge 0\), \(E[T] = \sum_{t \ge 0} P(T > t)\), because \(T\) is the sum of the
indicators of \(\{T > t\}\). Check it on the geometric wait: \(P(T > t) = (1-p)^t\), which sums to \(\tfrac1p\).

**Wald's identity.** Add up independent draws \(X_1, X_2, \dots\) with the same distribution and stop at a time
\(T\) that depends only on what you have seen so far (and has finite mean). Then
\(E[X_1 + \dots + X_T] = E[X]\,E[T]\).

**Optimal stopping.** You may take what is on offer or continue. Define the **value** of a position as the
expected payoff under the best possible play from there. Then

$$V(\text{position}) = \max\big(\text{payoff if you stop now},\ E[V(\text{next position})]\big).$$

At the last step there is no choice, so start there and work backwards. Example: you are shown \(U\), uniform
on \([0, 1]\), and may keep it or swap it once for a fresh draw that you must keep. The fresh draw is worth
\(\tfrac12\), so keep \(U\) exactly when \(U > \tfrac12\); the game is worth
\(\tfrac12 \cdot \tfrac12 + \tfrac12 \cdot \tfrac34 = \tfrac58\). Allow a second swap and the bar rises to
\(\tfrac58\): the more chances remain, the pickier you should be. With no last step, the continuation is the
same game again, so \(V\) appears on both sides of its own equation, as \(E\) did in the geometric wait.

## The moves
1. **A count?** Write it as a sum of indicators and add up probabilities.
2. **A wait?** Break it into stages that are each geometric (\(1/p\)), or use the tail sum.
3. **Does a failure send you back to the start?** Write \(x = a + b\,x\) and solve.
4. **Two ways it can end?** Ignore the do-overs: \(a/(a+c)\). If the first round has special rules, condition on it.
5. **A decision?** Find the smallest state that determines the future, define its value, and fill the values
   in from the end: stop against continue.
6. **Check.** An extreme parameter (\(p = 1\), a one-sided die, a single card), a case small enough to enumerate,
   and the size of the answer.

## Worked example
Roll a fair die until the first six. What is the expected **total** of all the rolls, the six included?

*First step.* Let \(x\) be the answer. The first roll adds 3.5 on average, and with probability \(\tfrac56\) it is
not a six and the problem starts again: \(x = 3.5 + \tfrac56 x\), so \(x = 21\).

*Wald.* The number of rolls is a geometric wait with mean 6, each roll averages 3.5, and "stop at the first
six" looks only at the past: \(3.5 \times 6 = 21\). (Check: the rolls before the six average 3, there are 5 of
them on average, and \(5 \times 3 + 6 = 21\).)

*Indicators.* The total is \(\sum_j j\,N_j\), where \(N_j\) counts the rolls showing \(j\). \(N_6 = 1\). For
\(j \ne 6\), look only at the rolls showing \(j\) or 6: each is equally likely to be either, so the number of
\(j\)'s before the first six is the number of failures before a success with \(p = \tfrac12\), which is 1 on
average. So the total averages \(1 + 2 + 3 + 4 + 5 + 6 = 21\).

Three routes, one number. Cross-checking like this is the habit to build.

## Common traps
- **Linearity is for sums only.** \(E[XY]\), \(E[1/X]\) and \(E[\max(X, Y)]\) are not functions of \(E[X]\) and
  \(E[Y]\). For a die, \(E[1/X] \approx 0.41\) while \(1/E[X] \approx 0.29\).
- **Dependence does not matter for the mean of a sum, but it does for the variance**, which needs covariances.
- **The wrong bar when stopping.** Compare what you hold with the value of continuing, which already includes
  your future choices. It is not the average of one fresh draw.
- **What you keep is not a typical draw.** After selection the kept values are high on average. The same
  mechanism makes the best of twenty backtests look good.

## Reading plan
1. MIT Quant Bible, §2.2 (Expected value and variance): definitions, and linearity for dependent variables.
2. Zhou, ch. 4.5 (Expected value, variance & covariance): Connecting noodles, Coupon collection, Dice game,
   Card game.
3. Mosteller, problems 4 (Trials until first success), 14 (Collecting coupons), 45 (Average number of matches)
   and 40 (The first ace).
4. Conroy, A Collection of Dice Problems: problems 9, 12 and 32, then 27 with Appendix C (sums of dice), 34, 36
   and 37 (running sums), 56 and 58 (turn games), 62 and 63 (craps).
5. Zhou, ch. 5.3 (Dynamic programming): Dice game, World series, Dynamic dice game, Dynamic card game. Then
   Conroy, problems 14 and 74, and Mosteller, problem 47 (Choosing the largest dowry). For harder games,
   Conroy, problems 66 (Drop Dead), 67 (Threes), 68 (Pig) and 75.
6. Max Dama on Automated Trading, §3.2 (Probability): quick-fire versions to do against the clock.

Then work the problems in order, and run this topic's drills until the level-3 cards stop surprising you.
