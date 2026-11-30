### The idea
Two counters race to zero: the bid events you still need and the ask shares that are left. Nothing else about
the past matters, so the state is a pair \((i, j)\) and each event moves it to \((i-1, j)\) or \((i, j-1)\).
It is the oldest problem in probability, the "problem of points": two players need \(a\) and \(b\) more wins.

### Derivation
You need \(a = \text{ahead} + 1\) bid events (the queue in front, then your own share) before
\(b = \text{opposite}\) ask events. With \(q = 1 - p\),

$$P(i, j) = p\,P(i-1, j) + q\,P(i, j-1), \qquad P(0, j) = 1,\quad P(i, 0) = 0.$$

**Closed form.** The race is settled within \(a + b - 1\) events, so imagine all of them are played. You fill
exactly when at least \(a\) of them are bid events:

$$P = \Pr\big[\mathrm{Bin}(a + b - 1,\ p) \ge a\big] = \sum_{k=0}^{b-1} \binom{a-1+k}{k}\, p^{a} q^{k}.$$

The sum reads it off by where your fill lands: on the \(a\)-th bid event, after \(k < b\) ask events.

**Duration.** \(E(i, j) = 1 + p\,E(i-1, j) + q\,E(i, j-1)\) with \(E(0, j) = E(i, 0) = 0\), or

$$E = \frac{a}{p}\Pr\big[\mathrm{Bin}(a+b,\ p) \ge a+1\big] + \frac{b}{q}\Pr\big[\mathrm{Bin}(a+b,\ p) \le a-1\big].$$

### Sanity checks
- \(a = b\) and \(p = \tfrac12\) give exactly \(\tfrac12\) by symmetry: last in a queue of \(Q\), facing \(Q\).
- First in line you miss only if \(b\) ask events come first: \(P = 1 - q^{b}\).
- \(1 \le E \le a + b - 1\). Two against two with a fair coin: \(2.5\).

### What queue position is worth
Ten shares on each side, \(p = \tfrac12\). First in line fills with probability 0.999; with four ahead, 0.910;
last in line, 0.500. Now look at what a fill tells you. When the first order fills, nine shares still stand
behind it and the next tick is a coin flip. When the last order fills, the bid is empty: the price is about to
tick **down** through the level, every time. And when it does not fill, the price went up without it. Same
price, opposite information: that is adverse selection, and it is why a backtest that fills you whenever the
bid trades overstates a passive strategy.

### Usual mistakes
- Forgetting your own share (\(a = \text{ahead}\)).
- Reaching for gambler's ruin. That is one counter moving both ways; here each counter only falls.
- \(E = P\,\frac{a}{p} + (1 - P)\,\frac{b}{q}\). Conditioning on the winner changes how long the race lasts.
- Dividing by \(p\) or \(q\) at 0 or 1 in the closed form.

### Follow-ups an interviewer asks next
- **Where does \(p\) come from?** The rate of market sells plus cancels ahead of you, against market buys plus
  ask cancels.
- **New orders can join the queues?** Each queue becomes a birth-death process and the race a first-passage
  problem, solved numerically. Front still beats back.
- **Where else is this race?** A best-of-seven series: one team needs \(a\) more wins, the other \(b\).
