### The idea
At any moment at most one person is "displaced" and choosing at random. For passenger \(k\) only a few seats
matter: seat 1 and the seats of people who have not boarded yet. Whichever of *those* is picked first settles
everything, and by symmetry each is equally likely to be the first.

### Derivation
Fix \(k \ge 2\) and let \(S = \{1, k, k+1, \dots, n\}\), which has \(n - k + 2\) seats. Random picks are made by
passenger 1 and then by whoever finds their seat taken. A pick that lands on a seat \(j\) with \(1 < j < k\)
just hands the problem to passenger \(j\). Until some pick lands in \(S\), all of \(S\) is still free, and a
pick is uniform over the free seats, so the first pick that lands in \(S\) is uniform over \(S\):

- seat 1: the chain of displacements ends and everybody afterwards sits correctly;
- a seat \(j > k\): nobody is displaced again until passenger \(j\) boards, which is after \(k\);
- seat \(k\): passenger \(k\) is the one who loses out.

$$P(k \text{ gets seat } k) = 1 - \frac{1}{n-k+2} = \frac{n-k+1}{n-k+2} \quad (k \ge 2), \qquad P(1 \text{ gets seat } 1) = \frac1n .$$

Follow-up: add the indicators "passenger \(k\) is in the wrong seat".

$$E[\#\text{wrong}] = \Big(1 - \frac1n\Big) + \sum_{k=2}^{n} \frac{1}{n-k+2} = \Big(1 - \frac1n\Big) + \Big(\frac12 + \dots + \frac1n\Big) = H_{n-1},$$

the harmonic number \(1 + \frac12 + \dots + \frac{1}{n-1}\).

### Sanity checks
- \(k = n\) gives \(1/2\) for every \(n \ge 2\): it is seat 1 against seat \(n\). \(k = 2\) gives \(1 - 1/n\).
- The risk \(1/(n-k+2)\) sits at the back of the queue: \(1/2, 1/3, 1/4\) for the last three passengers.
- \(n = 3\) by hand: probabilities \((1/3,\ 2/3,\ 1/2)\), expected wrong seats \(3/2\).
- \(H_{99} \approx 5.18\): on a 100-seat plane only about five people are out of place on average.

### Usual mistakes
- Quoting \(1/2\) for every \(k\).
- Answering \(1 - 1/n\) for every \(k \ge 2\): that counts only a direct hit by passenger 1 and forgets the chain.
- Treating passenger 1 like the others (their answer is \(1/n\)), or missing \(n = 1\).
- Hunting for the distribution of the number of wrong seats when the mean only needs indicators.

### Follow-ups an interviewer asks next
- Which seats can the last passenger end up in? (Only seat 1 or seat \(n\).)
- Passenger 1 deliberately avoids seat 1 and picks uniformly among the rest. Last passenger's chance? (\(\frac{n-2}{2(n-1)}\): zero if seat \(n\) is hit directly, otherwise the usual \(1/2\).)
- How does the expected number of displaced people grow? (Like \(\ln n\), since \(H_{n-1} \approx \ln n + 0.577\).)
