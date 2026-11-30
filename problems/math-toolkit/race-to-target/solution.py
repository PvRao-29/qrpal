"""Race to a target: backward induction.

Work from the end. Call a running total "lost" if the player about to move from it loses against best play.
With steps 1..m, the totals target - 1, ..., target - m are won (move straight to target), so target - (m + 1)
is lost: every move from it lands on a won total. Repeating the argument, the lost totals are exactly those with
(target - total) divisible by m + 1: whatever the opponent adds (d), you add m + 1 - d and keep it that way.

So the first player loses iff (m + 1) divides target, and otherwise the unique winning first move is
target mod (m + 1), which hands the opponent a lost total.

General step set: no formula, but the same induction as a table. win[s] is True iff some legal step from s
lands on a total where the opponent loses; a total with no legal move is lost. Fill s = target down to 0.

Time O(1) for the 1..m game; O(target * len(steps)) time and O(target) space for the general one.
"""


def first_player_wins(target: int, max_step: int) -> bool:
    return target % (max_step + 1) != 0


def winning_first_move(target: int, max_step: int) -> int:
    r = target % (max_step + 1)
    return r if r else None


def winning_moves(target: int, steps: list) -> list:
    steps = sorted(set(steps))
    win = [False] * (target + 1)                 # win[s]: the player to move at total s wins
    for s in range(target - 1, -1, -1):
        win[s] = any(s + d <= target and not win[s + d] for d in steps)
    return [d for d in steps if d <= target and not win[d]]
