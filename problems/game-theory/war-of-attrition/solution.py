"""Discrete war of attrition.

Part 1. In a stationary mixed equilibrium each player quits in every round with positive probability, so quitting
now (payoff 0) is optimal now and the continuation value is 0. Player 1 staying gets q2 V1 + (1 - q2)(-c1 + 0);
indifference gives q2 = c1 / (V1 + c1), and likewise q1 = c2 / (V2 + c2): each rate is set by the OTHER player's
prize and cost. With r = (1 - q1)(1 - q2) the chance that a round ends in "both stay",
    P(1 wins) = (1 - q1) q2 / (1 - r),   P(2 wins) = q1 (1 - q2) / (1 - r),
    E[rounds with both staying] = r / (1 - r),   expected cost = (c1 + c2) r / (1 - r).
Both expected payoffs are 0, so the expected cost equals V1 P(1 wins) + V2 P(2 wins).

Part 2. Let W_t be a player's value at the start of round t (symmetric), W_(T+1) = V/2. Stage game in round t:
staying when the other stays is worth W_(t+1) - c; quitting is worth 0; staying when the other quits wins V.
- If W_(t+1) - c >= 0 staying is dominant: q_t = 0, W_t = W_(t+1) - c.
- Otherwise the symmetric equilibrium mixes: q_t V + (1 - q_t)(W_(t+1) - c) = 0, so
  q_t = (c - W_(t+1)) / (V + c - W_(t+1)) and W_t = 0.
The expected cost adds 2c (both pay) times P(both stay in round t), forwards.

Time O(1) for Part 1, O(T) for Part 2; space O(T).
"""


def attrition(V1, c1, V2, c2):
    q1, q2 = c2 / (V2 + c2), c1 / (V1 + c1)
    r = (1 - q1) * (1 - q2)
    end = 1 - r
    return {"quit": [q1, q2], "win": [(1 - q1) * q2 / end, q1 * (1 - q2) / end], "cost": (c1 + c2) * r / end}


def deadline_attrition(V, c, rounds):
    q = [0.0] * rounds
    W = V / 2
    for t in range(rounds - 1, -1, -1):
        if W - c >= 0:
            q[t], W = 0.0, W - c
        else:
            q[t], W = (c - W) / (V + c - W), 0.0
    reach, cost = 1.0, 0.0
    for qt in q:
        both_stay = reach * (1 - qt) ** 2
        cost += 2 * c * both_stay
        reach = both_stay
    return {"quit": q, "value": W, "cost": cost}
