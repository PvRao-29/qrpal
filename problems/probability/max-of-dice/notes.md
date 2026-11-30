### The idea
The maximum is at most \(m\) exactly when *every* die is at most \(m\), and independence turns that into a
\(k\)-th power. Everything about the maximum follows from that CDF. The minimum is the same problem with the
die read upside down (\(x \mapsto s + 1 - x\)).

### Derivation
With \(s\) sides, \(P(\max \le m) = (m/s)^k\), so

$$P(\max = m) = \frac{m^k - (m-1)^k}{s^k}.$$

Tail sum for the mean:

$$E[\max] = \sum_{m=1}^{s} P(\max \ge m) = \sum_{m=1}^{s}\Big[1 - \Big(\frac{m-1}{s}\Big)^k\Big] = s - \sum_{m=1}^{s-1}\Big(\frac ms\Big)^k .$$

For the minimum, \(P(\min \ge m) = \big(\frac{s-m+1}{s}\big)^k\), so \(E[\min] = \sum_{j=1}^{s} (j/s)^k\), and
\(E[\max] + E[\min] = s + 1\). Two d6: \(6 - \frac{1+4+9+16+25}{36} = \frac{161}{36}\) and \(\frac{91}{36}\).

**Uniforms.** \(n\) points cut \([0,1]\) into \(n+1\) gaps. The gaps are exchangeable (put \(n+1\) points on a
circle and cut it at one of them), so each has mean \(1/(n+1)\), and the \(j\)-th smallest point is the sum of
the first \(j\) gaps:

$$E[U_{(j)}] = \frac{j}{n+1}.$$

(The full law is Beta\((j,\ n-j+1)\).)

### Sanity checks
- \(k = 1\) gives \((s+1)/2\) for both. As \(k\) grows the max tends to \(s\) and the min to 1.
- For large \(s\), \(E[\max] \approx s\,\frac{k}{k+1} + \frac12\): the continuous answer plus half a face
  (\(4.5\) against the exact \(4.47\) for two d6).
- Advantage on a d20 is worth \(13.825 - 10.5 = 3.325\).

### Usual mistakes
- Using \((m/s)^k\) as \(P(\max = m)\). That is \(P(\max \le m)\); subtract the next one down.
- An off-by-one in the tail sum (\(P(X \ge m)\) against \(P(X > m)\)).
- Applying the continuous \(s\,k/(k+1)\) to a die, or writing \(j/n\) for the order statistic.

### Follow-ups an interviewer asks next
- Variance of the largest of \(n\) uniforms? (\(\frac{n}{(n+1)^2(n+2)}\).)
- Expected range, max minus min, of \(n\) uniforms? (\(\frac{n-1}{n+1}\).)
- Correlation between the min and the max of two uniforms? (\(1/2\).)
- You see the largest of \(k\) serial numbers drawn without replacement from \(1..N\). Estimate \(N\)? (\(M\,\frac{k+1}{k} - 1\), the German tank estimator.)
