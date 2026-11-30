"""Independent oracle for race-to-target: top-down minimax with memoisation, driven by an explicit stack.

A position (current total) is won for the player to move if some legal step leads to a position that is lost for
the opponent; a player with no legal step loses (so reaching the target wins). The reference fills a table
backwards from the target; this searches forward from 0. Part 1 is the same game with steps 1..max_step and is
covered for targets up to 20000.
"""


def _wins(target, steps):
    memo = {}
    stack = [0]
    while stack:
        s = stack[-1]
        if s in memo:
            stack.pop()
            continue
        nxt = [s + d for d in steps if s + d <= target]
        pending = [t for t in nxt if t not in memo]
        if pending:
            stack.extend(pending)
            continue
        memo[s] = any(not memo[t] for t in nxt)
        stack.pop()
    return memo


def _moves(target, steps):
    memo = _wins(target, steps)
    return [d for d in sorted(steps) if d <= target and not memo[d]]


def first_player_wins(target, max_step):
    return bool(_moves(target, range(1, max_step + 1)))


def winning_first_move(target, max_step):
    m = _moves(target, range(1, max_step + 1))
    return m[0] if m else None


def winning_moves(target, steps):
    return _moves(target, steps)


def covers(t):
    if t["call"] == "winning_moves":
        return True
    return t["args"][0] <= 20000 and t["args"][1] <= 200
