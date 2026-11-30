### The idea
Every answer here is one of three rules. Equally likely outcomes: count the favourable ones and divide.
"At least one": subtract "none" from 1. "A or B": add, then remove what you counted twice. The last part asks
what is left of the union rule when you are not told the overlap.

### Derivation
**Two dice.** There are \(s^2\) equally likely ordered pairs \((a, b)\). The total is \(t\) when \(b = t - a\) is
also a face, which leaves \(t - 1\) choices of \(a\) for \(t \le s + 1\) and \(2s + 1 - t\) above that:

$$P(\text{sum} = t) = \frac{s - |t - (s+1)|}{s^2} \qquad (2 \le t \le 2s).$$

**At least one.** All \(n\) trials fail with probability \((1-p)^n\), so \(P(\text{at least one}) = 1 - (1-p)^n\).

**Unions.** Adding \(P(A)\) and \(P(B)\) counts the overlap twice:

$$P(A \cup B) = P(A) + P(B) - P(A \cap B),$$

$$P(A \cup B \cup C) = \sum \text{singles} - \sum \text{pairs} + \text{triple}.$$

(A point in all three events is counted \(3 - 3 + 1 = 1\) time.)

**Bounds.** \(P(\text{neither}) = 1 - P(A) - P(B) + P(A \cap B)\), and the overlap is only constrained by
\(\max(0,\ P(A) + P(B) - 1) \le P(A \cap B) \le \min(P(A), P(B))\). Hence

$$\max\big(0,\ 1 - P(A) - P(B)\big) \;\le\; P(\text{neither}) \;\le\; 1 - \max\big(P(A), P(B)\big).$$

The top is reached when one event sits inside the other, the bottom when they overlap as little as possible.

### Sanity checks
- The triangle \(1, 2, \dots, s, \dots, 2, 1\) adds up to \(s^2\); the most likely total is \(s + 1\), with probability \(1/s\).
- For small \(np\), \(1 - (1-p)^n \approx np\), and it is always below \(np\). Four rolls for a six: \(0.518\), not \(4/6\).
- Rain: \([0, 0.3]\), and the independent answer \(0.18\) lies inside. Independence is one point of the range, not its middle.

### Usual mistakes
- Treating the \(2s - 1\) totals, or unordered pairs, as equally likely.
- Answering \(np\) for "at least one"; it passes 1.
- Forgetting to add the triple overlap back.
- Quoting \((1 - P(A))(1 - P(B))\) when nobody said independent.

### Follow-ups an interviewer asks next
- How many rolls for a 95% chance of a six? (\((5/6)^n \le 0.05\): \(n = 17\).)
- How many terms does inclusion-exclusion have for \(n\) events? (\(2^n - 1\).)
- A quick upper bound on a union when the overlaps are unknown? (The union bound: the sum of the probabilities.)
- What dependence makes a dry weekend most likely? (Rain on Saturday only when it also rains on Sunday.)
