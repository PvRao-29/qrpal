### The idea
An experiment can only tell apart as many possibilities as it has distinguishable outcomes. Count the outcomes
to get an upper bound, then design a labelling of the possibilities that uses every outcome. This "counting =
information" argument settles a whole family of puzzles.

### Derivation
**Upper bound.** Look at one tester at the end. Either they showed poison in round 1, or in round 2, …, or in
round \(r\), or never: \(r + 1\) possible histories. With \(t\) testers there are at most \((r+1)^t\) joint
histories. Your final answer is a function of the history, so you cannot separate more than \((r+1)^t\) bottles.
Choosing later rounds adaptively does not help: it changes which history occurs, not how many exist.

**The bound is reached.** Label the bottles \(0, 1, \dots, (r+1)^t - 1\) and write each label in base \(r + 1\)
with \(t\) digits, one digit per tester. In round \(d\) (for \(d = 1, \dots, r\)) tester \(i\) drinks from every
bottle whose \(i\)-th digit is \(d\). A digit of 0 means that tester never drinks from that bottle. If the
poisoned bottle has digits \((d_1, \dots, d_t)\), tester \(i\) shows poison in round \(d_i\), or never if
\(d_i = 0\). The history spells out the label. No tester is needed after falling ill, because each tester meets
the poisoned bottle at most once. So

$$\text{max\_bottles} = (r+1)^t, \qquad \text{min\_testers} = \min\{t : (r+1)^t \ge N\} = \lceil \log_{r+1} N \rceil .$$

Compute the second with integers (multiply up until you reach \(N\)), not with a float logarithm.

**Balance scale.** One weighing has three outcomes, so \(w\) weighings distinguish at most \(3^w\) coins. To
reach it, split the suspects into three groups as equal as possible and weigh two groups of equal size: the
heavier pan, or the group left out if they balance, holds the counterfeit. The suspects shrink to
\(\lceil n/3 \rceil\), giving \(\lceil \log_3 n \rceil\) weighings.

### Sanity checks
- One round: binary labels. 10 testers handle \(2^{10} = 1024\) bottles, the classic answer for 1000 bottles.
- Two rounds: \(3^{10} = 59049\). An extra round raises the **base**; an extra tester raises the exponent.
- One tester and \(r\) rounds: \(r + 1\) bottles. Try one bottle per round; if nothing happens it is the last one.
- "Nobody falls ill" is a valid outcome and identifies the all-zeros bottle, which nobody drinks.

### Usual mistakes
- Thinking a second round merely doubles the capacity (\(2 \cdot 2^t\)), or squares it (\(4^t\)). It is \(3^t\).
- Forgetting the bottle that nobody tastes, and answering \(2^t - 1\).
- `math.ceil(math.log(n, base))`. Floats round both ways: `math.log(125, 5)` is 3.0000000000000004, so 125
  bottles and 4 rounds would get 4 testers instead of 3, while for \(n = 3^{31} + 1\) the logarithm comes out
  just below 31 and the answer is one short.
- For the scale, splitting in halves. Halving uses only two of the three outcomes: \(\log_2 n\) weighings.

### Follow-ups an interviewer asks next
- Expected number of testers who fall ill with 1000 bottles and binary labels, poison uniformly random?
  (The average number of 1 bits in the labels \(0..999\): 4.93.)
- 12 coins, one counterfeit that may be heavier **or** lighter; find it and say which, in 3 weighings?
  (24 possibilities \(\le 27\) outcomes, so counting does not rule it out, and it can be done. With 13 coins
  there are 26 possibilities, still \(\le 27\), yet it cannot be done: the counting bound is necessary, not
  sufficient.)
- Twenty questions: how many yes/no questions to identify one of a million items? (\(\lceil \log_2 10^6 \rceil = 20\).)
- Two poisoned bottles? (Outcomes must separate \(\binom{N}{2}\) pairs, and the neat digit scheme no longer
  works: this is group testing, a much harder problem.)
