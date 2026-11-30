### The idea
The state is the score, or equally "A needs \(i\) more wins, B needs \(j\)". Both questions are filled in
backwards from the finished series on that grid. For the hedge, the unknown is not a probability but the profit
you must be holding at each score so that one more even-money bet can reach both required values next.

### Derivation
**Series probability.** With \(P(0, j) = 1\) and \(P(i, 0) = 0\),

$$P(i, j) = p\,P(i-1, j) + (1-p)\,P(i, j-1),$$

and the answer is \(P(w, w)\). In closed form, A wins iff A takes at least \(w\) of \(2w-1\) games (pretend they
are all played): \(\sum_{k=w}^{2w-1} \binom{2w-1}{k} p^k (1-p)^{2w-1-k}\).

**The hedge.** Let \(W(i, j)\) be the profit the plan needs at that state, with \(W(0, j) = +S\) and
\(W(i, 0) = -S\). Betting \(x\) on A must land on the right value either way:

$$W(i,j) + x = W(i-1,j), \qquad W(i,j) - x = W(i,j-1).$$

Two equations, two unknowns:

$$W(i,j) = \tfrac12\big(W(i-1,j) + W(i,j-1)\big), \qquad x = \tfrac12\big(W(i-1,j) - W(i,j-1)\big).$$

So \(W = S\,(2Q - 1)\), where \(Q\) is the series probability with a fair coin, and the bet is \(S\) times the
chance that the next game is decisive under a fair coin:

$$x(i, j) = S\,\binom{i+j-2}{i-1}\Big/ 2^{\,i+j-2}.$$

Best of seven at 0-0: \(100 \cdot \binom{6}{3} / 64 = 31.25\).

### Sanity checks
- \(W(w, w) = 0\): the plan costs nothing to start, as it must when every bet is fair.
- At \(w-1\) all, the bet is the whole stake. At 3-0 it is \(100/8 = 12.5\): you are already up 87.5.
- The first bet shrinks like \(S/\sqrt{\pi w}\) for long series: early games matter less.

### Usual mistakes
- Betting \(S / w\) or \(S / (2w-1)\) per game. The bet must change with the score.
- Dragging \(p\) into the hedge. The plan must hit ±S on **every** path, so it is pinned down by arithmetic,
  not by expectations. The "probability" \(\tfrac12\) appears only because the bets are priced at even money.
- Mixing up "wins so far" with "wins still needed" when indexing the grid.

### Follow-ups an interviewer asks next
- What if single-game bets pay odds implying probability \(q \ne \tfrac12\)? (Same backward induction with
  \(q\) in place of \(\tfrac12\): that is risk-neutral pricing on a binomial tree, and the bet is the delta.)
- If you believe \(p = 0.6\), is the hedge still right? (Yes for replication. Whether you *want* to hedge is a
  different question.)
- Expected number of games in a best-of-seven with \(p = \tfrac12\)? (\(\tfrac{93}{16} \approx 5.81\).)
- Probability the series goes to a deciding game? (\(\binom{2w-2}{w-1} (p(1-p))^{w-1}\); \(\tfrac{5}{16}\) for even teams.)
