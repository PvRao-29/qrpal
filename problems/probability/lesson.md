## Why this matters
Most numbers a researcher reports are probability statements in disguise. "The signal works" says that
\(P(\text{up} \mid \text{signal})\) beats the base rate. "The backtest passed" is evidence, and what it is worth
depends on how often a useless strategy passes too. "One of forty variants looked good" is an at-least-one
event. The rules below are few, and most real mistakes (a forgotten base rate, an assumed independence, the
wrong conditioning event) misapply one of them.

## From zero

**Sample space and events.** An experiment has a set of possible outcomes, the sample space \(\Omega\). An
**event** is a set of outcomes. A probability gives every event a number between 0 and 1, with \(P(\Omega) = 1\),
and probabilities of events that cannot happen together add. For two dice, \(\Omega\) is the 36 ordered
pairs \((a, b)\).

**Counting.** When all outcomes are equally likely, \(P(A) = |A| / |\Omega|\). "The dice add to 8" is
\(\{(2,6), (3,5), (4,4), (5,3), (6,2)\}\): \(5/36\). The pairs are equally likely; the totals are not. Counting
tools: independent choices multiply, \(n\) things can be ordered in \(n!\) ways, and \(k\) of them chosen in
\(\binom nk\) ways.

**Complement.** \(P(\text{not } A) = 1 - P(A)\). Its main use is "at least one": the chance of at least one
head in three flips is \(1 - \tfrac18 = \tfrac78\).

**Union.** \(P(A \cup B) = P(A) + P(B) - P(A \cap B)\), because adding counts the overlap twice. One die,
\(A\) = even, \(B\) = at least 5: \(\tfrac36 + \tfrac26 - \tfrac16 = \tfrac46\). Disjoint events just add, and
always \(P(A \cup B) \le P(A) + P(B)\). For three events: add the singles, subtract the pairwise overlaps, add
back the triple overlap.

**Conditional probability.** \(P(A \mid B) = P(A \cap B) / P(B)\): shrink the world to \(B\) and renormalise.
Given that two dice add to 8, five outcomes remain and two of them contain a six, so
\(P(\text{a six} \mid \text{total } 8) = \tfrac25\). Read backwards it is the multiplication rule
\(P(A \cap B) = P(B)\,P(A \mid B)\): two aces off the top of a deck have probability
\(\tfrac{4}{52} \cdot \tfrac{3}{51} = \tfrac{1}{221}\).

**Independence.** \(A\) and \(B\) are independent when \(P(A \cap B) = P(A)\,P(B)\), which is the same as
\(P(A \mid B) = P(A)\): learning \(B\) tells you nothing about \(A\). For one card, "heart" and "king" are
independent (\(\tfrac1{52} = \tfrac14 \cdot \tfrac1{13}\)). Independence is what lets you multiply; it
must be given or argued, never assumed.

**Total probability.** If the cases \(B_1, \dots, B_k\) are mutually exclusive and cover everything,
\(P(A) = \sum_i P(B_i)\,P(A \mid B_i)\).

**Bayes' rule.** \(P(B \mid A) = P(A \mid B)\,P(B) / P(A)\) turns "how likely is the evidence under each
hypothesis" into "how likely is each hypothesis given the evidence". With two hypotheses, use odds:

$$\underbrace{\frac{P(H \mid E)}{P(\text{not } H \mid E)}}_{\text{posterior odds}} = \underbrace{\frac{P(H)}{P(\text{not } H)}}_{\text{prior odds}} \times \underbrace{\frac{P(E \mid H)}{P(E \mid \text{not } H)}}_{\text{likelihood ratio}} .$$

Say 5% of days are event days, and an alert fires on 60% of event days and 10% of ordinary days. Prior odds
\(1 : 19\), likelihood ratio 6, posterior odds \(6 : 19\), so \(P(\text{event} \mid \text{alert}) = \tfrac{6}{25}\).
(Odds \(a : b\) mean probability \(\tfrac{a}{a+b}\).) Independent pieces of evidence multiply the odds.

**Random variables.** A random variable \(X\) is a number determined by the outcome. A discrete one has a
probability mass function \(P(X = k)\); a continuous one has a density \(f\), with
\(P(a \le X \le b) = \int_a^b f\). Both have a CDF \(F(x) = P(X \le x)\), a mean \(E[X]\) and a variance
\(E[(X - E[X])^2]\).

- **Binomial\((n, p)\)**: the number of successes in \(n\) independent trials.
  \(P(X = k) = \binom nk p^k (1-p)^{n-k}\), mean \(np\), variance \(np(1-p)\). Ten fair flips give exactly five
  heads with probability \(252/1024 \approx 0.246\).
- **Geometric\((p)\)**: the number of trials up to and including the first success.
  \(P(X = k) = (1-p)^{k-1}p\), \(P(X > k) = (1-p)^k\), mean \(1/p\). Memoryless: past failures change nothing.
- **Uniform\((0, 1)\)**: density 1 on \([0, 1]\), so the probability of an interval is its length. Mean
  \(\tfrac12\), variance \(\tfrac1{12}\).
- **Normal\((\mu, \sigma^2)\)**: the bell curve, density
  \(\frac{1}{\sigma\sqrt{2\pi}}\,e^{-(x-\mu)^2/(2\sigma^2)}\). About 68%, 95% and 99.7% of the mass lies within
  one, two and three \(\sigma\) of \(\mu\). Sums of many independent terms are close to normal, so a binomial
  with large \(n\) looks like a normal with mean \(np\) and standard deviation \(\sqrt{np(1-p)}\).

**Order statistics of uniforms.** The largest of \(n\) independent uniforms is at most \(x\) exactly when all
of them are: \(P(\max \le x) = x^n\). Differentiating gives the density \(n x^{n-1}\), so
\(E[\max] = \tfrac{n}{n+1}\), and by the symmetry \(x \mapsto 1 - x\), \(E[\min] = \tfrac{1}{n+1}\). For two
uniforms: \(\tfrac23\) and \(\tfrac13\). "All of them are at most \(x\)" opens any question about a maximum.

**The unit square.** Two independent uniforms \((X, Y)\) are one point spread evenly over the unit square, so
probabilities are areas. How likely is the larger to be more than twice the smaller? The region \(y > 2x\) is
the triangle with corners \((0,0)\), \((0,1)\), \((\tfrac12, 1)\), area \(\tfrac14\); its mirror image
\(x > 2y\) is another \(\tfrac14\). Answer: \(\tfrac12\). Draw first, integrate only if you must.

## The moves
1. **Name the outcomes** and check they are equally likely.
2. **"At least one"**: use the complement.
3. **"Or"**: the union rule; only disjoint events simply add.
4. **"Given"**: keep the outcomes of the conditioning event and renormalise.
5. **A hidden cause** (which coin, sick or healthy): total probability forwards, Bayes in odds backwards.
6. **A maximum or minimum**: start from the CDF.
7. **Two uniform quantities**: draw the square.
8. **Check the extremes**: \(p = 0\), \(p = 1\), \(n = 1\).

## Worked example
A bag holds a 4-sided, a 6-sided and a 12-sided die. You draw one at random and roll a 5.

*How likely was that?* Total probability: \(\tfrac13\big(0 + \tfrac16 + \tfrac1{12}\big) = \tfrac1{12}\).

*Which die is it?* The d4 cannot show a 5. The priors are equal, so the posterior odds of d6 against d12 are
the likelihood ratio \(\tfrac16 : \tfrac1{12} = 2 : 1\), and \(P(\text{d6} \mid 5) = \tfrac23\).

*You roll the same die again. Chance of another 5?* Average over what the die might be:
\(\tfrac23 \cdot \tfrac16 + \tfrac13 \cdot \tfrac1{12} = \tfrac5{36}\). That is more than the \(\tfrac1{12} = \tfrac3{36}\)
you started with. The rolls are independent once you know the die, but while you do not, the first roll is
evidence about the second.

## Common traps
- **Counting things that are not equally likely**: totals of two dice, unordered pairs.
- **Reversing a conditional.** \(P(\text{alert} \mid \text{event}) = 0.6\) but \(P(\text{event} \mid \text{alert}) = 0.24\).
  The gap is the base rate.
- **Independent is not mutually exclusive.** Exclusive events with positive probability are as dependent as
  events get: one rules the other out.
- **Multiplying without independence.** With unknown dependence you can only bound the answer.
- **How you learned it matters.** "At least one coin is heads" and "this coin is heads" are different events.

## Reading plan
1. MIT Quant Bible, §2.1 (Conditional Probability and Bayes' Theorem) and §2.3 (Random Variables: the table of
   distributions), then the first question of §7.3 (rain at the weekend).
2. Zhou, ch. 4.1 (Coin toss game, Card game, Drunk passenger, N points on a circle) and ch. 4.2 (Poker hands,
   Hopping rabbit, Birthday problem).
3. Zhou, ch. 4.3: Boys and girls, All-girl world?, Unfair coin, Dart game, Dice order, Monty Hall problem.
4. Bester, questions 15 and 41 (the two Bayes questions: a disease test, a double-headed coin), then
   question 24 and §2.2 (Stick breaking).
5. Max Dama, §3.2 (Probability): the pancakes, the two coins behind a curtain, the diagnostic test.
6. Zhou, ch. 4.4 (Meeting probability, Probability of triangle) and ch. 4.6 (Expected value of max and min,
   Correlation of max and min, Random ants).
7. Mosteller, a first ten: problems 1 (The sock drawer), 2 (Successive wins), 3 (The flippant juror),
   4 (Trials until first success), 5 (Coin in square), 6 (Chuck-a-luck), 13 (The prisoner's dilemma),
   19 (Isaac Newton helps Samuel Pepys), 31 (Birthday pairings), 32 (Finding your birthmate). Keep 33, 34, 43,
   47 and 48 for later.

Then work the problems in order and run the drills until the level-3 cards stop surprising you.
