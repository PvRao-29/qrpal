### The idea
Dice set aside are final, so their total is sunk and the only state is the number of dice still in hand.
Let \(E_n\) be the expected total still to come with \(n\) dice in hand under best play. Every choice after a
roll is then priced the same way: what you keep now, plus the value of the smaller game you leave yourself.

### Derivation
Score the dice (a 3 scores 0, other faces their value) and sort the scores of a roll:
\(v_1 \le v_2 \le \dots \le v_n\). If you set aside \(j\) dice they should be the \(j\) lowest, since which dice
you keep changes only the sum kept, not the game that remains. So, with \(E_0 = 0\),

$$E_n = \frac{1}{6^n} \sum_{\text{rolls}} \ \min_{1 \le j \le n} \big( v_1 + \dots + v_j + E_{n-j} \big).$$

The minimum starts at \(j = 1\) because one die must go, and the best \(j\) is the answer to `best_keep`.

**One die, two dice.** \(E_1 = \tfrac16(1 + 2 + 0 + 4 + 5 + 6) = 3\). With two dice the second die is kept when
\(v_2 < E_1 = 3\), so \(E_2 = \tfrac{1}{36} \sum \big(v_1 + \min(v_2, 3)\big) = \tfrac{79}{18}\).

**What a die in hand costs.** Going from \(n - 1\) to \(n\) dice in hand raises the expected total by
\(E_n - E_{n-1}\): 3, 1.39, 0.84, 0.60, 0.42 for \(n = 1, \dots, 5\). An extra die is cheap when you hold many,
because you can wait for threes. That is the right yardstick for a die, not the single-die average of 3:

- Four dice show 3-1-2-4. Keeping only the 3 leaves \(E_3 = 5.23\); keeping the 1 as well costs
  \(1 + E_2 = 5.39\). **Roll the 1 again.**
- But you cannot decide one die at a time. With 3-3-2-2, keeping one 2 costs \(2 + E_1 = 5\), worse than
  stopping at the threes (\(E_2 = 4.39\)), yet keeping both 2s costs 4, the best of all. The minimum has to
  run over every \(j\).

**Counting rolls.** A roll matters only through its sorted scores. A sorted roll with \(c_i\) dice of score
\(i\) arises in \(\frac{n!}{c_0!\,c_1!\,c_2!\,c_4!\,c_5!\,c_6!}\) orders, and there are only \(\binom{n+5}{5}\)
sorted rolls: 792 for seven dice and 15,504 for fifteen, against \(6^{15} \approx 4.7 \times 10^{11}\) ordered ones.
Loop over sorted rolls and weight each by its number of orders.

### Sanity checks
- \(E = 3,\ \tfrac{79}{18},\ \tfrac{2261}{432},\ \tfrac{544369}{93312},\ \tfrac{13613549985}{6^{12}}\), that is
  3, 4.389, 5.234, 5.834, 6.254 for one to five dice.
- The value creeps up with more dice (7.07 for ten, 7.24 for fifteen), because each extra die costs less.
- Simple rules with five dice: "keep only threes (or the lowest die if there are none)" scores 6.80;
  "keep every 3, 1 and 2" scores 7.33; adding dice one at a time while it helps scores 6.31. Optimal is 6.25.
- The best and second-best options never tie; for hands of up to eight dice they differ by at least 0.155.

### Usual mistakes
- Dropping the rule that one die must be kept. Then you would wait for threes forever and the answer is 0.
- Scoring a 3 as 3, or maximising instead of minimising.
- Keeping any die that scores less than 3. That is right only when a single die would be left to roll.
- Choosing dice greedily, one at a time. It gets 3-3-2-2 wrong and gives 5.246 instead of 5.234 for three dice.
- Carrying the running total in the state. It is harmless but multiplies the work, and it hides the structure.

### Follow-ups an interviewer asks next
- Chance of a perfect 0 with five dice if you play only for that? (Keep only threes:
  \(Z_n = \sum_{k \ge 1} \binom{n}{k} (\tfrac16)^k (\tfrac56)^{n-k} Z_{n-k}\), giving about 2.1%.)
- Two players, lowest total wins, and you go second knowing the score to beat? (The objective becomes the
  probability of beating it, so the running total joins the state: \((\text{dice in hand}, \text{total so far})\).)
- What if you may keep nothing but pay a fee per roll? (The forced die is what stops you waiting for threes; a
  fee does the same job, and the recursion gains a constant in the continuation term.)
