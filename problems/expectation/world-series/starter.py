def series_win_prob(p: float, wins_needed: int) -> float:
    """P(A wins a first-to-`wins_needed` series) when A wins each game independently with probability p."""
    pass


def bet_at(wins_needed: int, stake: float, a_wins: int, b_wins: int) -> float:
    """Follow-up: amount to bet on A in the next game at score a_wins : b_wins, to finish at +/- stake."""
    pass


def first_game_bet(wins_needed: int, stake: float) -> float:
    """Follow-up: the bet on the very first game, i.e. bet_at(wins_needed, stake, 0, 0)."""
    pass
