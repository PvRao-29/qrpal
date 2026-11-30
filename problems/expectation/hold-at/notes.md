### The idea
The turn total is the only state. A hold rule fixes what you do at every total, so its value is a recursion
with no decisions in it. The best hold then comes from a one-roll comparison: what a roll adds on average
against the total it puts at risk.

### Derivation
**Value of a hold rule.** Let \(W(t)\) be the expected score from a turn total of \(t\). With \(s\) faces and bust
face \(b\),

$$W(t) = t \ \ (t \ge \text{hold}), \qquad W(t) = \frac1s \sum_{j \ne b} W(t + j) \ \ (t < \text{hold}),$$

and the answer is \(W(0)\). The bust face contributes 0. Fill in \(t = \text{hold} + s - 1\) down to 0.

**Where to hold.** Let \(S\) be the sum of the safe faces, \(S = \tfrac{s(s+1)}{2} - b\). At a total of \(t\), one
more roll and then stopping is worth \(\frac1s \sum_{j \ne b} (t + j) = \frac{(s-1)\,t + S}{s}\), a change of

$$\frac{S - t}{s}.$$

So rolling gains while \(t < S\) and loses once \(t > S\). The gain falls as \(t\) rises and totals only go up,
so once rolling stops paying it never pays again: looking one roll ahead is the whole decision, and no rule
of any kind beats "roll below \(S\), stop above". At \(t = S\) the two choices are worth exactly the same, so
holding at \(S\) and at \(S + 1\) tie, and the smallest best hold is

$$\text{best hold} = S = \frac{s(s+1)}{2} - b.$$

Ordinary Pig: \(S = 2 + 3 + 4 + 5 + 6 = 20\). You risk \(t\) with probability \(\tfrac16\) to gain 4 on average
with probability \(\tfrac56\): \(\tfrac56 \cdot 4 = \tfrac{t}{6}\) at \(t = 20\).

### Sanity checks
- Hold at 20 or 21: \(\tfrac{492303203}{60466176} \approx 8.14\) points per turn, and the turn scores nothing about
  62% of the time (64% for 21). Most turns bust, and the average is still 8.
- The value is above 8 for every hold from 17 to 24, so the peak is flat. Far from it the cost is real:
  hold at 2 earns \(\tfrac{10}{3}\) and hold at 100 earns 1.04.
- "Roll exactly \(k\) times" is worth \((\tfrac56)^k \cdot 4k\), at best 8.04 (\(k = 5\) or 6). A rule that looks
  at the total beats one that counts rolls.

### Usual mistakes
- "A roll averages 3.5 and usually survives, so keep rolling." The stake grows with the total; the gain does not.
- Off by one at the threshold: you stop at `hold` **or more**, and the first total at or past `hold` can
  overshoot it by up to \(s - 1\).
- Finding the best hold by scanning float values and keeping the last maximum, which returns \(S + 1\).

### Follow-ups an interviewer asks next
- Two bust faces instead of one? (Same argument with \(k\) bust faces: one more roll changes the expected score
  by \((S - kt)/s\), so hold at \(S/k\). If both 1 and 6 bust, hold at \(14/2 = 7\).)
- Is hold-at-20 the best way to win a game to 100? (No. It maximises points per turn; near the end, or when
  behind, the right play depends on both scores, and the full game is a dynamic programme over
  (my score, opponent's score, turn total).)
- How many rolls does a hold-at-20 turn take? (About 3.75 on average, busts included.)
