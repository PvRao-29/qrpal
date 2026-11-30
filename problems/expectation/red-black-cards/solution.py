"""Red and black: optimal stopping on a shuffled deck.

Part 1. Let V(r, b) be the expected FUTURE winnings under optimal play when r red and b black cards are still
face down. Money already won is sunk and does not affect what is best from here, so (r, b) is the whole state.
Stopping is worth 0 more. Turning a card is worth +1 with probability r / (r + b) and -1 otherwise, plus the
value of the smaller deck:

    V(r, b) = max( 0,  r/(r+b) * (1 + V(r-1, b))  +  b/(r+b) * (-1 + V(r, b-1)) ),

with V(0, b) = 0 (only losses left: stop) and V(r, 0) = r (only wins left: take them all).
The table is filled row by row keeping a single row: O(red * black) time, O(black) space.

Follow-up. Betting now wins with probability m = r / (r + b), the fraction of red among the face-down cards.
If one more card is turned first, the new fraction is (r-1)/(r+b-1) with probability r/(r+b) and r/(r+b-1) with
probability b/(r+b), which averages to exactly r/(r+b). So m is a martingale: whatever rule picks the moment,
the expected fraction of red at that moment is the starting fraction. Every rule wins with probability
r / (r + b), and the game is worth

    (r - b) / (r + b)

no matter how it is played. O(1).
"""


def card_game_value(red: int, black: int) -> float:
    row = [0.0] * (black + 1)                    # V(0, b) = 0
    for r in range(1, red + 1):
        row[0] = float(r)                        # V(r, 0) = r; row[b] still holds V(r-1, b) for b >= 1
        for b in range(1, black + 1):
            turn = (r * (1.0 + row[b]) + b * (row[b - 1] - 1.0)) / (r + b)
            row[b] = turn if turn > 0.0 else 0.0
    return row[black]


def next_card_bet_value(red: int, black: int) -> float:
    return (red - black) / (red + black)
