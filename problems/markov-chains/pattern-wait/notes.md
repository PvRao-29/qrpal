### The idea
Every pattern with probability \(P\) occurs once per \(1/P\) draws in the long run. What differs is whether
occurrences can overlap. A pattern that overlaps itself arrives in clumps, the clumps are further apart, and the
first one takes longer to show up. Each way the pattern overlaps itself adds one term to the wait.

### Derivation
Run a fair casino. Before every draw a new gambler stakes 1 on the pattern's first symbol. A win on a symbol of
probability \(q\) pays \(1/q\) times the stake, and the gambler lets it all ride on the next symbol of the
pattern; one miss and that gambler is out. Every bet is fair, so (money staked) minus (money held by gamblers)
is a martingale starting at 0.

Stop at \(T\), the draw that completes the pattern. Staked so far: \(T\). The gambler who arrived \(j\) draws ago
is still alive exactly when the last \(j\) symbols of the pattern equal its first \(j\), and then holds
\(1/P(\text{first } j \text{ symbols})\). Optional stopping gives

$$E[T] = \sum_{j \,:\, \text{prefix}_j = \text{suffix}_j} \frac{1}{P(\text{prefix}_j)} .$$

So 65 waits 36, 66 waits \(36 + 6 = 42\), HTH waits \(8 + 2 = 10\) and HHH waits \(8 + 4 + 2 = 14\).

**Race.** Let \((x : y) = \sum_j 1/P(y_1 \dots y_j)\) over the \(j\) where the last \(j\) symbols of \(x\) are the
first \(j\) of \(y\). Stop at the first completion of either pattern and run the casino twice, once with
gamblers betting on \(a\) and once on \(b\):

$$E[T] = p_a (a:a) + p_b (b:a) = p_a (a:b) + p_b (b:b) \quad\Longrightarrow\quad
\frac{p_a}{p_b} = \frac{(b:b) - (b:a)}{(a:a) - (a:b)} .$$

THH against HHH: \((14 - 0) : (8 - 6) = 7 : 1\).

### Sanity checks
- One symbol: \(1/p\). A run of \(k\): \(\sum_{j \le k} p^{-j}\), the streak formula.
- No self-overlap gives exactly \(1/P\), the shortest wait possible for that probability.
- \(7/8\) directly: HHH wins only if the first three flips are HHH; otherwise a T sits in front of the first HHH.

### Usual mistakes
- Answering \(1/P(\text{pattern})\) for every pattern, or \(2^j\) weights with a biased coin.
- Falling back to "nothing matched" after a miss. Chasing 65, the rolls 6, 6 still leave you holding a 6.
- Settling the race by comparing expected waits.
- Using the race formula when one pattern sits inside the other: for TH against HTHH it gives 0.9, the truth is 1.

### Follow-ups an interviewer asks next
- Without martingales? (Automaton whose state is the longest matched prefix; one linear equation per state.)
- Variance of the wait? (\(E[T]^2 - \sum (2j - 1)/P(\text{prefix}_j)\) over the same overlaps; HH gives 22.)
- Best reply to a three-flip pattern \(xyz\)? (Play \(\bar{y}xy\); it wins with probability at least \(2/3\).)
