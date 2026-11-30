"""The drunk passenger.

Passenger 1 owns seat 1. For passenger k >= 2 look only at the seats S = {1, k, k+1, ..., n}: seat 1 plus
the seats whose owners have not boarded before k. Until somebody picks a seat in S, every one of them is
free, and each random pick (by passenger 1 or by a displaced passenger) is uniform over the free seats, so
the FIRST pick that lands in S is uniform over its n - k + 2 seats.

  - lands on seat 1: the displacement chain ends, everyone after that sits correctly;
  - lands on seat j > k: nobody is displaced again until passenger j boards, after k;
  - lands on seat k: passenger k is the one who loses out.

    P(passenger k gets seat k) = 1 - 1/(n - k + 2) = (n - k + 1) / (n - k + 2)     for k >= 2
    P(passenger 1 gets seat 1) = 1/n

Follow-up, by linearity: E[# passengers in a wrong seat] = (1 - 1/n) + sum_{k=2..n} 1/(n - k + 2)
                                                         = 1 + 1/2 + ... + 1/(n-1) = H_{n-1}.

Time O(1) for the probability, O(n) for the harmonic sum. Space O(1).
"""


def prob_own_seat(n: int, k: int) -> float:
    if k == 1:
        return 1.0 / n
    return (n - k + 1) / (n - k + 2)


def expected_wrong_seats(n: int) -> float:
    return sum(1.0 / j for j in range(1, n))
