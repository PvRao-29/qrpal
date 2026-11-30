---
title: Trailing Zeros of a Factorial
difficulty: Medium
order: 11
minutes: 15
tags: number theory, factorials
refs: Zhou, ch. 2.2 (Trailing zeros)
---
\(100!\) has 158 digits. How many zeros does it end with? You cannot compute the factorial for the sizes asked
here, so count the zeros by reasoning about where they come from.

```
trailing_zeros(n: int) -> int
```

Return the number of trailing zeros in the decimal expansion of \(n!\).

### Example
```
trailing_zeros(4)    -> 0      # 24
trailing_zeros(5)    -> 1      # 120
trailing_zeros(10)   -> 2      # 3628800
trailing_zeros(25)   -> 6
trailing_zeros(100)  -> 24
```

### Follow-up: any base
Return the number of trailing zeros of \(n!\) when it is written in base `base`. Equivalently: the largest \(k\)
such that \(\text{base}^k\) divides \(n!\).

```
trailing_zeros_base(n: int, base: int) -> int
```

```
trailing_zeros_base(100, 10)  -> 24
trailing_zeros_base(5, 2)     -> 3      # 120 = 1111000 in binary
trailing_zeros_base(100, 16)  -> 24
trailing_zeros_base(8, 12)    -> 2      # 40320 = 12^2 * 280
trailing_zeros_base(20, 5120) -> 1
```

### Constraints
- \(0 \le n \le 10^{18}\) (with \(0! = 1\)), \(2 \le \text{base} \le 10^{9}\).
- Answers are exact integers. Use integer arithmetic only: floating-point division or logarithms go wrong at this
  size.

### What the interviewer is probing
- Do you turn "trailing zeros" into "factors of 10" and then into counting one prime?
- Do you remember that 25, 125, … contribute more than one factor each?
- In the general base, do you find the binding prime correctly, rather than assuming it is the largest one?
