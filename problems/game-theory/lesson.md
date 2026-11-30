## Why this matters
Every trade has someone on the other side who chose to be there. Quoting a market, bidding in an opening auction,
competing with other liquidity providers for the same order, deciding how fast to trade on information: each is a
game, where your best action depends on what others do, and theirs on yours. Game theory gives the vocabulary
(best responses, equilibrium, commitment, information) and a few exact tools: linear programming, backward induction
and order statistics.

## From zero

**Games and best responses.** A game lists players, their strategies and a payoff for every strategy profile. A
**best response** to the others' strategies is one that maximises your payoff given theirs. A strategy is **strictly
dominated** if another strategy pays strictly more against everything the opponents might do; a rational player
never uses it, and if rationality is common knowledge you can delete dominated strategies round after round.
*Weak* dominance (never worse, sometimes better) is a much less reliable tool.

**Nash equilibrium.** A profile in which every player is best-responding to the others. Many games have no
equilibrium in pure strategies (matching pennies), so players **mix**: choose at random with fixed probabilities.
The key fact: a player who mixes must be indifferent between everything they mix over, or they would drop the
worse option. So in matching pennies each side plays heads half the time; any other mix would give the opponent a
strictly better reply. Nash proved that every finite game has at least one equilibrium in mixed strategies.

**Zero-sum games.** When one player's gain is the other's loss, the row player can guarantee \(\max_x \min_y x^\top A y\)
and the column player can hold them to \(\min_y \max_x x^\top A y\). Von Neumann's **minimax theorem** says these
are equal: the game has a value. Finding it is a linear program, and the two players' programs are each other's
**dual**. LP duality in one line: if \(Ax \le b\), \(x \ge 0\) and \(A^\top y \ge c\), \(y \ge 0\), then
\(c^\top x \le y^\top A x \le b^\top y\). At the optimum the two sides meet, and **complementary slackness** says which
inequalities must be tight.

**Correlated equilibrium.** A mediator draws a profile from a distribution and tells each player only their own
part. If obeying is always a best response given what your recommendation reveals, the distribution is a correlated
equilibrium. The conditions are linear in the probabilities, so the set is a polytope; it contains every Nash
equilibrium and often much better outcomes (a traffic light is the standard picture).

**Sequential games.** When players move in turn, solve from the end: at each decision, the mover picks the best
continuation, given how everyone will play afterwards. The result is a **subgame-perfect** equilibrium: no player
relies on a threat they would not carry out. Moving first can be an advantage (commitment) or a disadvantage
(revealing your hand), and patience is bargaining power.

**Auctions.** Bidders with **private values** know what the item is worth to them. In a **second-price** auction
your bid only decides whether you win, never the price, so bidding your value is weakly dominant. In a
**first-price** auction bidding your value earns nothing, so you shade, trading a lower chance of winning against a
bigger margin. The **revenue equivalence theorem**: with independent private values, risk-neutral bidders, the same
rule for who wins and a lowest type who expects nothing, every auction raises the same expected revenue. With
**common values** (the item is worth the same to everyone, and each bidder holds an estimate), winning is bad news:
you win when the others' estimates are lower. That is the **winner's curse**, and a rational bidder conditions on it.

**Impartial games.** In games like Nim, where both players have the same moves and the last mover wins, label each
position lost (every move leads to a won position) or won (some move leads to a lost one). The
**Sprague–Grundy theorem** compresses any such game to a number, its Grundy value: the smallest non-negative integer
not among the values of the positions you can move to. A position is lost exactly when its value is 0, and a sum of
independent games is lost exactly when the XOR of the values is 0.

**Strategic trading.** An insider who knows the asset's value trades against a market maker who sees only total
order flow, informed plus noise. The market maker sets prices as conditional expectations given the flow; the
insider trades knowing that every unit moves the price. That two-sided best response is Kyle's model, the origin of
"Kyle's lambda".

## The moves
1. **Write the best response, then solve for its fixed point.** For continuous choices, a first-order condition
   per player; for discrete ones, a table of best replies.
2. **Indifference sets the opponent's mix.** In a mixed equilibrium, your probabilities are whatever makes the
   *other* player indifferent.
3. **Delete dominated strategies first.** It shrinks the game and sometimes solves it.
4. **Zero-sum means LP.** Maximise the guaranteed payoff; read the other side from the dual. Shift payoffs to make
   the value positive when it helps.
5. **Backward induction for anything sequential.** Solve the last stage, substitute, repeat. With no last stage,
   look for stationarity: the game looks the same every round.
6. **Pretend to be another type.** In an auction, ask what a bidder of value \(v\) gains by bidding as if their value
   were \(z\); setting the derivative to zero at \(z = v\) gives a differential equation for the bid.
7. **Condition on the event that matters.** Winning, being pivotal, being filled: each one carries information.
8. **Find the order of computation that kills the cycles.** Most dynamic games have a natural order (decreasing
   score sums, increasing time) in which only small loops remain.

## Worked example
**An all-pay auction.** Two bidders with values independent and Uniform(0, 1). Both pay their bids; the higher bid
wins. Find the symmetric equilibrium bid \(b(v)\) and the seller's expected revenue.

Suppose the rival uses an increasing \(b\). If you, with value \(v\), bid \(b(z)\), you win when the rival's value is
below \(z\), probability \(z\), and pay \(b(z)\) regardless:

$$\pi(z) = v\,z - b(z).$$

In equilibrium \(z = v\) must be optimal, so \(\pi'(v) = v - b'(v) = 0\): \(b'(v) = v\). The lowest type wins nothing
and should bid nothing, \(b(0) = 0\), so \(b(v) = v^2/2\).

Check: a bidder of value 0.8 bids 0.32, wins with probability 0.8, and earns \(0.64 - 0.32 = 0.32\). Bidding as a
0.6 type would cost 0.18 and win with probability 0.6, earning \(0.48 - 0.18 = 0.30\), less.

Revenue: each bidder pays \(E[V^2/2] = 1/6\), so the seller collects \(1/3\). A second-price auction with the same
bidders raises the expected second-highest value, also \(1/3\): revenue equivalence, even though here losers pay too.

## Common traps
- Solving for your own mixture from your own indifference. Your payoffs pin down the opponent's mix.
- Eliminating weakly dominated strategies and trusting the result: the order of deletion can change it.
- Forgetting that the opponent re-optimises: treating their strategy as fixed in a sequential or repeated game.
- Assuming a unique equilibrium. Many games have several; say which one you mean (symmetric, subgame-perfect,
  welfare-maximising) before computing it.
- Bidding your estimate in a common-value auction, or quoting your fair value to flow that chooses when to hit you.
- Comparing floating-point payoffs for exact indifference. Decide ties exactly when they decide the answer.

## Reading plan
1. This topic's own problems in order: dominance and 2x2 equilibria first, then zero-sum games and LP duality, then
   auctions, competition and bargaining, and the three hard problems last.
2. Max Dama on Automated Trading, §5.3 (Pitfalls), the paragraph on adverse selection: the winner's curse as it
   shows up in limit-order fills.
3. Conroy, A Collection of Dice Problems, problem 68, for the rules of Pig (it asks about a single turn; the race
   is the game-theoretic version).
4. In this repo: the market-making lesson for adverse selection and Glosten–Milgrom quotes (the competitive market
   maker you meet again in Kyle's model), and the expectation lesson for backward induction and optimal stopping.
