"""Independent oracle for Heston: no closed-form characteristic function and a different inversion formula.

Characteristic function: E[exp(i u ln S_T)] = exp(i u (ln S + (r - q) T) + A(T) + B(T) v0), where A and B solve
the Riccati equations of the affine model,
    B' = -(u^2 + i u)/2 + (i rho sigma u - kappa) B + sigma^2 B^2 / 2,   A' = kappa theta B,   A(0) = B(0) = 0.
They are solved without the closed form: B = -w'/(c2 w) linearises the Riccati equation into a constant-coefficient
second-order ODE, stepped exactly with a 2x2 matrix exponential (Taylor series with scaling and squaring), and
A = -(kappa theta / c2) log w(T) with the complex logarithm accumulated continuously as a sum of small steps (the
"rotation count"), so no branch of the logarithm is ever chosen by a formula.
Price: Lewis's single-integral formula
    C = S e^{-qT} - sqrt(S K) e^{-(r + q) T / 2} / pi * int_0^inf Re[e^{i u k} psi(u - i/2)] / (u^2 + 1/4) du,
with k = ln(S/K) + (r - q) T and psi the characteristic function of ln(S_T/S) - (r - q) T. The integrand is even
in u and analytic in a strip, so the trapezoidal rule with step 0.1 converges exponentially (error ~ e^{-pi/h});
puts by parity. check() tests the Black-Scholes limit (tiny vol of vol) and that
the call price is decreasing and convex in strike."""
import cmath
import math

TOLERANCE = {"rtol": 1e-7, "atol": 1e-8}


def _expm1_2(M):
    """exp(M) - I for a 2x2 complex matrix: Taylor series without the identity, then squaring as X <- 2X + X^2."""
    norm = max(abs(M[0][0]) + abs(M[0][1]), abs(M[1][0]) + abs(M[1][1]))
    sq = 0
    while norm > 0.5:
        norm /= 2
        sq += 1
    A = [[x / 2 ** sq for x in row] for row in M]
    X = [[0j, 0j], [0j, 0j]]
    term = [[1 + 0j, 0j], [0j, 1 + 0j]]
    for k in range(1, 30):
        term = [[(term[i][0] * A[0][j] + term[i][1] * A[1][j]) / k for j in range(2)] for i in range(2)]
        X = [[X[i][j] + term[i][j] for j in range(2)] for i in range(2)]
    for _ in range(sq):
        X = [[2 * X[i][j] + X[i][0] * X[0][j] + X[i][1] * X[1][j] for j in range(2)] for i in range(2)]
    return X


def _riccati(u, T, kappa, theta, sigma, rho):
    """(A(T), B(T)) for complex u. With B = -w'/(c2 w) the Riccati equation becomes the linear, constant-coefficient
    equation w'' - c1 w' + c0 c2 w = 0, w(0) = 1, w'(0) = 0, stepped with exp(M dt) = I + X for the 2x2 matrix M
    (X = exp(M dt) - I is computed directly, so steps close to the identity keep their digits). The state is kept
    normalised as (1, w'/w); each step multiplies w by 1 + delta, and log w accumulates log(1 + delta) as
    2 atanh(delta / (2 + delta)), so it is continuous in t and accurate when delta is tiny (small sigma).
    Then B = -(w'/w)(T)/c2 and A = -(kappa theta / c2) log w(T)."""
    c0 = -0.5 * (u * u + 1j * u)
    c1 = 1j * rho * sigma * u - kappa
    c2 = 0.5 * sigma * sigma
    M = [[0j, 1 + 0j], [-c0 * c2, c1]]
    bound = abs(c1) + 2 * abs(c0 * c2) ** 0.5 + 1.0
    n = max(64, int(bound * T / 0.25) + 1)
    X = _expm1_2([[x * (T / n) for x in row] for row in M])
    y = 0j                                   # w'/w
    logw = 0j
    for _ in range(n):
        delta = X[0][0] + X[0][1] * y
        ny = X[1][0] + (1 + X[1][1]) * y
        logw += 2 * cmath.atanh(delta / (2 + delta))
        y = ny / (1 + delta)
    return -kappa * theta / c2 * logw, -y / c2


def _psi(u, T, v0, kappa, theta, sigma, rho):
    """Characteristic function of ln(S_T/S) - (r - q) T."""
    A, B = _riccati(u, T, kappa, theta, sigma, rho)
    return cmath.exp(A + B * v0)


def heston_cf(u, S, T, r, q, v0, kappa, theta, sigma, rho):
    z = cmath.exp(1j * u * (math.log(S) + (r - q) * T)) * _psi(complex(u), T, v0, kappa, theta, sigma, rho)
    return [z.real, z.imag]


def heston_call(S, K, T, r, q, v0, kappa, theta, sigma, rho):
    k = math.log(S / K) + (r - q) * T
    # The integrand is even in u and analytic in the strip |Im u| < 1/2 (poles of 1/(u^2 + 1/4)), so the
    # trapezoidal rule on the whole line converges like exp(-pi / h): h = 0.1 leaves ~1e-14.
    h, tot, quiet, j = 0.1, 0.0, 0, 0
    while quiet < 20:
        u = j * h
        val = (cmath.exp(1j * u * k) * _psi(u - 0.5j, T, v0, kappa, theta, sigma, rho)).real / (u * u + 0.25)
        tot += val * h * (0.5 if j == 0 else 1.0)
        quiet = quiet + 1 if abs(val) < 1e-17 else 0
        j += 1
    return S * math.exp(-q * T) - math.sqrt(S * K) * math.exp(-(r + q) * T / 2) / math.pi * tot


def heston_put(S, K, T, r, q, v0, kappa, theta, sigma, rho):
    return heston_call(S, K, T, r, q, v0, kappa, theta, sigma, rho) - S * math.exp(-q * T) + K * math.exp(-r * T)


def check(ref):
    fails = []
    N = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
    S, K, T, r, q = 100, 110, 0.75, 0.03, 0.01
    sd = 0.2 * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q) * T) / sd + sd / 2
    bs = S * math.exp(-q * T) * N(d1) - K * math.exp(-r * T) * N(d1 - sd)
    h = ref["heston_call"](S, K, T, r, q, 0.04, 1.0, 0.04, 1e-4, 0.0)
    if abs(h - bs) > 1e-6 * bs:
        fails.append(f"tiny vol of vol: Heston {h} vs Black-Scholes {bs}")
    cs = [ref["heston_call"](100, k, 1, 0.02, 0, 0.04, 1.5, 0.05, 0.6, -0.7) for k in range(60, 161, 5)]
    if any(b > a for a, b in zip(cs, cs[1:])):
        fails.append("call price not decreasing in strike")
    if any(cs[i - 1] - 2 * cs[i] + cs[i + 1] < -1e-10 for i in range(1, len(cs) - 1)):
        fails.append("call price not convex in strike")
    return fails
