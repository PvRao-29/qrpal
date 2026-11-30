"""Channel capacity: the binary symmetric channel in closed form, any small channel by Blahut-Arimoto.

I(X;Y) = H(Y) - H(Y|X) for an input distribution r and channel W(y|x); capacity C = max_r I.

BSC(eps): H(Y|X) = H2(eps) whatever the input, and H(Y) <= 1 with equality for a uniform input, so
C = 1 - H2(eps). H2 uses log1p for the 1 - eps term.

Blahut-Arimoto: with q = rW the output distribution and D_x = D(W(.|x) || q) (in nats),
    r_new(x) = r(x) exp(D_x) / sum_x' r(x') exp(D_x').
Each step does not decrease I, and for every r, I(r) <= C <= max_x D_x (the second bound holds because C is a
max-min: C = max_r min_q sum_x r(x) D(W_x || q)). So
    lower = log sum_x r(x) exp(D_x)  (= the I of the next iterate's starting point, a lower bound on C)
    upper = max_x D_x
bracket C, and the loop stops when they are within 1e-13 nats. Started from the uniform input.

Time O(|X| |Y|) per iteration; space O(|X| |Y|).
"""
import math

LN2 = math.log(2)


def _h2(e):
    if e <= 0 or e >= 1:
        return 0.0
    return -(e * math.log(e) + (1 - e) * math.log1p(-e)) / LN2


def bsc_capacity(eps):
    return 1.0 - _h2(eps)


def input_information(px, W):
    ny = len(W[0])
    q = [math.fsum(px[x] * W[x][y] for x in range(len(px))) for y in range(ny)]
    terms = [px[x] * W[x][y] * math.log(W[x][y] / q[y])
             for x in range(len(px)) for y in range(ny) if px[x] > 0 and W[x][y] > 0]
    return math.fsum(terms) / LN2


def channel_capacity(W):
    nx, ny = len(W), len(W[0])
    r = [1.0 / nx] * nx
    for _ in range(200000):
        q = [math.fsum(r[x] * W[x][y] for x in range(nx)) for y in range(ny)]
        Dx = [math.fsum(W[x][y] * math.log(W[x][y] / q[y]) for y in range(ny) if W[x][y] > 0) for x in range(nx)]
        m = max(Dx)
        e = [r[x] * math.exp(Dx[x] - m) for x in range(nx)]
        z = math.fsum(e)
        lower, upper = m + math.log(z), m
        if upper - lower < 1e-13:
            break
        r = [v / z for v in e]
    return max(0.0, (lower + upper) / 2 / LN2)
