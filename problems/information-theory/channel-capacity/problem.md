---
title: Channel Capacity by Blahut-Arimoto
difficulty: Medium
order: 6
minutes: 25
tags: channel capacity, blahut-arimoto, mutual information
---
A discrete memoryless **channel** takes an input symbol \(x\) and returns an output \(y\) with probability
`W[x][y]` \(= P(Y = y \mid X = x)\) (each row sums to 1). If you choose inputs with distribution \(r\), the channel
carries \(I(X;Y)\) bits per use. Its **capacity** is the most it can carry:

$$C = \max_{r} I(X;Y) = \max_r \sum_{x,y} r(x)\,W(y\mid x)\log_2\frac{W(y\mid x)}{q(y)}, \qquad q(y) = \sum_x r(x)\,W(y\mid x).$$

(Shannon's theorem says this is the highest rate at which bits can be sent with vanishing error; you only need the
optimisation.) Logs are base 2, \(0 \log 0 = 0\).

**Part 1.**
- `bsc_capacity(eps)`: the binary symmetric channel flips each bit with probability \(\varepsilon\). Derive its
  capacity in closed form.
- `input_information(px, W)`: \(I(X;Y)\) in bits for a given input distribution `px`.

**Part 2.** `channel_capacity(W)` for any small channel. There is no closed form in general. \(I\) is concave in
\(r\), so this is a concave maximisation over the simplex; the classic method is the **Blahut-Arimoto** iteration:
with \(D_x = \sum_y W(y\mid x)\ln\frac{W(y\mid x)}{q(y)}\) computed from the current \(r\),

$$r_{\text{new}}(x) = \frac{r(x)\,e^{D_x}}{\sum_{x'} r(x')\,e^{D_{x'}}}.$$

You need a stopping rule that guarantees the answer to \(10^{-9}\): find two quantities computable from the current
\(r\) that bracket \(C\) (one of them is \(\max_x D_x\)) and stop when they meet.

```
bsc_capacity(eps: float) -> float
input_information(px: list, W: list) -> float
channel_capacity(W: list) -> float
```

### Example
```
bsc_capacity(0.0)     -> 1.0
bsc_capacity(0.5)     -> 0.0
bsc_capacity(0.11)    -> 0.5000840
input_information([0.5, 0.5], [[1, 0], [0.5, 0.5]])           -> 0.3112781
channel_capacity([[1, 0], [0.5, 0.5]])                          -> 0.3219281   # the Z channel
channel_capacity([[0.7, 0.3, 0], [0, 0.3, 0.7]])                 -> 0.7         # 30% of symbols erased
channel_capacity([[1, 0], [0, 1], [0.5, 0.5]])                   -> 1.0
```
For the Z channel, the uniform input is not optimal: which input distribution is, and why does it send the
reliable symbol more often?

### Constraints
- \(0 \le \varepsilon \le 1\). Channels have 1 to 6 inputs and 1 to 6 outputs; entries are \(\ge 0\) and rows sum to 1
  (to about \(10^{-6}\): treat the given numbers as exact).
- `bsc_capacity` and `input_information` are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)),
  `channel_capacity` to \(10^{-9}\) relative or absolute.
- Every test case converges within a few thousand Blahut-Arimoto iterations with a sound stopping rule.

### What the interviewer is probing
- Can you get \(1 - H_2(\varepsilon)\) by bounding \(H(Y)\), and say why \(\varepsilon = 1\) is as good as \(\varepsilon = 0\)?
- Do you know why \(I\) is concave in the input distribution, and how the iteration's update is derived (alternating
  maximisation over \(r\) and a "backward" channel)?
- Can you produce an upper bound on \(C\) to stop on, and say what the optimal input looks like (the KKT
  condition: every input in use has the same \(D_x\), equal to \(C\))?
