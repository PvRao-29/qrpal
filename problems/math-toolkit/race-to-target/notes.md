### The idea
In a game with no chance and no hidden information, every position is either **won** or **lost** for the player
about to move. You find out which by starting at the end and working backwards: a position is won if *some* move
leads to a lost position, and lost if *every* move leads to a won one. This is backward induction.

### Derivation
Write \(m\) for `max_step` and think in terms of the distance \(d = \text{target} - \text{total}\) still to go.

- \(d = 1, \dots, m\): won. Add \(d\) and finish.
- \(d = m + 1\): lost. Any move leaves \(d\) between 1 and \(m\), which is won for the opponent.
- \(d = m + 2, \dots, 2m + 1\): won. Move to \(d = m + 1\).
- \(d = 2(m+1)\): lost, and so on.

By induction the lost positions are exactly the distances divisible by \(m + 1\). The strategy behind it: if the
opponent adds \(s\), you add \(m + 1 - s\). Each pair of moves then reduces \(d\) by exactly \(m + 1\), so a
distance that is a multiple of \(m + 1\) stays one until it hits 0 on your move.

So the first player wins exactly when \((m+1) \nmid \text{target}\), and the winning opening move is

$$\text{target} \bmod (m + 1),$$

the only move that leaves a multiple of \(m + 1\). For target 50 and \(m = 10\): \(50 \bmod 11 = 6\), and the
first player then says 6, 17, 28, 39, 50.

**General steps.** There is no formula, but the labelling still works as a table. Let `win[s]` say whether the
player to move at total \(s\) wins. Fill \(s\) from `target` down to 0:

$$\text{win}[s] = \text{any legal step } k \text{ with } \text{win}[s + k] = \text{False}.$$

A total with no legal move has an empty "any", which is False: lost. The winning first moves are the steps \(k\)
with `win[k]` False. Cost: \(O(\text{target} \times |\text{steps}|)\).

### Sanity checks
- \(m = 1\): players alternate adding 1, so the first player wins exactly when the target is odd. The rule says
  "target not divisible by 2".
- For steps \(\{1, 3, 4\}\) the lost distances are \(0, 2, 7, 9, 14, 16, \dots\): those congruent to 0 or 2 mod 7.
  Any finite step set gives an eventually periodic pattern, but the period is not obvious in advance.

### Usual mistakes
- Thinking forward from 0 and trying to enumerate the game tree.
- Using \(\text{target} \bmod m\) instead of \(m + 1\). The pair of moves you can always force sums to \(m + 1\).
- Returning 0 as the "winning move" when the remainder is 0. Zero is not a legal move; that case is a loss.
- In the follow-up, forgetting that a player can be stuck short of the target, and that being stuck loses.

### Follow-ups an interviewer asks next
- Whoever reaches the target **loses**? (Race to \(\text{target} - 1\) instead: lost distances are \(d \equiv 1 \pmod{m+1}\).)
- Why is this the same skeleton as optimal stopping? (Value of a state = best action given the already-computed
  values of later states; here the values are just win and lose.)
- Several piles, take from one pile per turn (Nim)? (Lost positions are those whose pile sizes XOR to 0.)
- Would you bet on this game if offered the first move at target 50? (Everything you have: the outcome is certain.)
