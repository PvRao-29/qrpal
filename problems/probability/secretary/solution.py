"""The secretary problem (ranks only), and its full-information cousin (values seen).

Cutoff rule "reject the first r - 1, then take the first candidate who beats everyone before them".
Condition on the position k of the best candidate (each position has probability 1/n). If k < r the best is
thrown away. If k >= r you are still waiting when k arrives exactly when nobody in positions r..k-1 was a
best-so-far, i.e. when the best of the first k - 1 candidates sits among the first r - 1: probability
(r - 1)/(k - 1). So

    P_n(r) = sum_{k=r..n} (1/n) (r - 1)/(k - 1) = (r - 1)/n * (1/(r-1) + 1/r + ... + 1/(n-1)),    P_n(1) = 1/n.

Best r: P_n(r + 1) - P_n(r) = (T(r) - 1)/n with T(r) = 1/r + ... + 1/(n-1). T decreases in r, so P rises
while T(r) > 1 and the best cutoff is the smallest r with T(r) <= 1 (a tie T(r) = 1 only happens for n = 2).
With that r, P_n(r) = ((r - 1) T(r) + 1)/n. For large n, T(r) ~ ln(n/r), so r ~ n/e and P -> 1/e.

Full information, maximising the expected value kept: let V_k be the value of the game with k draws still to
come (V_0 = 0). Facing a draw x with k more to come, keep it iff x >= V_k, so

    V_{k+1} = E[max(X, V_k)] = V_k^2 + (1 - V_k^2)/2 = (1 + V_k^2)/2:      0, 1/2, 5/8, 89/128, ...

Time O(n) for every function; space O(1) (O(n) for the list of thresholds).
"""


def success_prob(n: int, r: int) -> float:
    if r == 1:
        return 1.0 / n
    harmonic = 0.0
    for j in range(n - 1, r - 2, -1):          # 1/(r-1) + ... + 1/(n-1), small terms first
        harmonic += 1.0 / j
    return (r - 1) / n * harmonic


def best_cutoff(n: int) -> list:
    r, tail = n, 0.0                           # tail = T(r) = 1/r + ... + 1/(n-1)
    while r > 1 and tail + 1.0 / (r - 1) <= 1.0:
        tail += 1.0 / (r - 1)
        r -= 1
    return [r, ((r - 1) * tail + 1.0) / n]


def thresholds(n: int) -> list:
    values = [0.0]                             # values[k] = V_k
    for _ in range(n - 1):
        values.append((1.0 + values[-1] ** 2) / 2.0)
    return values[::-1]                        # first draw has n - 1 to come, the last has none


def stopping_value(n: int) -> float:
    v = 0.0
    for _ in range(n):
        v = (1.0 + v * v) / 2.0
    return v
