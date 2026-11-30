---
title: Time to Absorption
difficulty: Medium
order: 5
minutes: 25
tags: markov chain, absorbing states, linear system
refs: Conroy, A Collection of Dice Problems, problem 7 and Appendix D (Markov Chain Facts); Zhou, ch. 5.1 (Markov chain); MIT Quant Bible, §7.5
---
Most "how long until" and "who gets there first" puzzles become the same computation once the states are
named. This problem is that computation.

`P` is the transition matrix of a Markov chain on states \(0, \dots, m-1\): `P[s][t]` is the probability of going
from `s` to `t` in one step, and every row sums to 1. A state `a` is **absorbing** when `P[a][a] == 1`; every
other state is transient. Absorbing states can sit anywhere in the numbering and there may be several.

Return the expected number of steps until the chain, started at `start`, first stands on an absorbing state.

```
expected_steps(P: list, start: int) -> float
```

### Example
```
P = [[0.5,  0.5, 0.0 ],
     [0.25, 0.0, 0.75],
     [0.0,  0.0, 1.0 ]]

expected_steps(P, 0) -> 4.0
expected_steps(P, 1) -> 2.0
expected_steps(P, 2) -> 0.0     # already absorbed
```

### Follow-up: where does it end up?
Return a list of length \(m\) whose entry `a` is the probability that the chain started at `start` is eventually
absorbed in state `a`. Entries of transient states are 0. If `start` is absorbing, the list is 1 at `start` and
0 elsewhere.

```
absorption_probs(P: list, start: int) -> list
```

```
# a walk on 0..3 that steps up with probability 2/3; both ends absorb
P = [[1,   0,   0,   0  ],
     [1/3, 0,   2/3, 0  ],
     [0,   1/3, 0,   2/3],
     [0,   0,   0,   1  ]]

absorption_probs(P, 1) -> [0.428571..., 0.0, 0.0, 0.571428...]    # 3/7 and 4/7
expected_steps(P, 1)   -> 2.142857...                             # 15/7
```

### Where the test matrices come from
- A die is rolled until the last six rolls are all different. State: length of the current run of different
  rolls.
- Two ants sit on opposite vertices of an octahedron and take turns (A first) stepping to one of the four
  neighbouring vertices at random, until one steps onto the other. States: (adjacent or opposite, who moves
  next), plus "A stepped onto B" and "B stepped onto A".
- Gambler's ruin, coupon collecting, and random chains.

### Constraints
- \(1 \le m \le 80\). Entries are non-negative floats; rows sum to 1 up to rounding.
- Absorbing rows are exact (`P[a][a] == 1`). A transient state may still have a self-loop probability very
  close to 1.
- There is at least one absorbing state, and from every state some absorbing state can be reached, so
  absorption is certain and the answers are finite.
- Chains can be slow: expected step counts go up to about \(10^6\). Solve the linear system (Gaussian
  elimination is fine at this size) instead of running the chain forward.
- Answers are checked to a relative tolerance of \(10^{-9}\) (and \(10^{-12}\) absolute, for the zeros).

### What the interviewer is probing
- Can you go from first-step equations to one matrix statement: which block of `P` you invert and what the
  right-hand side is for each question?
- Do you keep the absorbing states out of the system, and count the self-loops of transient states correctly?
- Given a word problem, can you choose a state that is small but still Markov (run length, not the last six
  rolls; distance and mover, not both ants' positions)?
