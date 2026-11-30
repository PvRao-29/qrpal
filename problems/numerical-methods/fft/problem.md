---
title: The Fast Fourier Transform
difficulty: Medium
order: 17
minutes: 30
timeout: 30
tags: fft, divide and conquer, convolution
---
The discrete Fourier transform turns a sequence into its frequencies: spectral analysis of returns, periodic
intraday patterns, fast convolution of probability distributions (the P&L distribution of a sum of independent
positions), and characteristic-function option pricing. Computed from its definition it costs \(O(n^2)\); the
**fast Fourier transform** gets it in \(O(n \log n)\) by divide and conquer.

$$X_k = \sum_{j=0}^{n-1} x_j\, e^{-2\pi i\,jk/n}, \qquad k = 0, \dots, n - 1.$$

The input is given as its real and imaginary parts. Return the transform the same way, or `None` unless \(n\) is a
power of two (\(n \ge 1\)).

```
fft(re: list, im: list) -> list        # [re of X, im of X]
```

### Example
```
fft([5.0], [0.0])                         -> [[5.0], [0.0]]
fft([1.0, 2.0, 3.0, 4.0], [0.0] * 4)      -> [[10.0, -2.0, -2.0, -2.0], [0.0, 2.0, 0.0, -2.0]]
fft([1.0] + [0.0] * 7, [0.0] * 8)         -> [[1.0] * 8, [0.0] * 8]
fft([1.0, 2.0, 3.0], [0.0] * 3)           -> None
```

### Follow-up: exact convolution
The coefficients of the product of two polynomials are the convolution \(c_k = \sum_j a_j b_{k-j}\). Return the
convolution of two integer sequences, as integers, using your FFT. (`[]` if either is empty.)

```
convolve(a: list, b: list) -> list
```

```
convolve([1, 2, 3], [4, 5])     -> [4, 13, 22, 15]
convolve([1, -2, 3], [-4, 5])   -> [-4, 13, -22, 15]
```

### Constraints
- `fft`: \(n \le 65536\); the hidden tests include \(n = 65536\), far too large for the \(O(n^2)\) sum within the
  30-second limit. Each output is checked to a relative \(10^{-9}\), with an absolute tolerance of \(10^{-11}\)
  times \(\sum_j (|\text{re}_j| + |\text{im}_j|)\).
- `convolve`: up to 16,384 coefficients each, each at most 1000 in absolute value. The answer must be exact
  integers; the schoolbook \(O(nm)\) product is too slow for the largest test.

### What the interviewer is probing
- Can you derive the even/odd split \(X_k = E_k + w^k O_k\), \(X_{k + n/2} = E_k - w^k O_k\), and its cost?
- Do you know the iterative form (bit reversal, then butterflies) and why it is preferred to recursion?
- Numerics: computing twiddles by repeated multiplication accumulates error; rounding after an FFT convolution is
  exact only while the floating-point error stays below one half.
