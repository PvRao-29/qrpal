### The idea
A Sharpe ratio is a signal-to-noise ratio: mean excess return per unit of standard deviation. Annualising
multiplies the per-period ratio by \(\sqrt{P}\). A t-statistic is the same ratio multiplied by \(\sqrt{n}\)
instead, so the two differ only by the length of the track record.

### Derivation
With \(n\) per-period excess returns, mean \(\bar r\) and sample standard deviation \(s\) (denominator \(n-1\)), the
per-period Sharpe is \(\bar r / s\). If returns are i.i.d., a year's return has mean \(P \bar r\) and standard
deviation \(\sqrt{P}\, s\), so

$$\text{SR} = \frac{P\,\bar r}{\sqrt{P}\,s} = \frac{\bar r}{s}\sqrt{P}.$$

The information ratio is the same formula on active returns \(r_p - r_b\); its denominator is the tracking error.

The t-statistic of the mean is \(t = \bar r / (s/\sqrt{n}) = (\bar r / s)\sqrt{n}\). Put \(n = P \cdot \text{years}\)
and \(\bar r / s = \text{SR}/\sqrt{P}\):

$$t = \text{SR}\,\sqrt{\text{years}} \quad\Longrightarrow\quad \text{years} = \left(\frac{t}{\text{SR}}\right)^2.$$

The sampling frequency cancels: looking at the same years more often does not create evidence about the mean.

### Sanity checks
- Sharpe 1 needs 4 years for \(t = 2\); Sharpe 2 needs 1 year; Sharpe 0.5 needs 16 years.
- A daily Sharpe of 0.1 is \(0.1\sqrt{252} \approx 1.6\) annualised. A high-frequency desk with Sharpe 10 has
  \(t = 2\) after about two weeks, which is why such desks can judge a strategy quickly and a macro fund cannot.
- Leverage scales mean and sd together, so the Sharpe of excess returns does not change.

### Usual mistakes
- Dividing by \(n\) instead of \(n - 1\), or multiplying by \(P\) instead of \(\sqrt{P}\).
- Using raw returns when the question says excess, or subtracting the risk-free rate twice.
- Trusting \(\sqrt{P}\) when returns are autocorrelated. Positive autocorrelation (smoothed or illiquid marks) makes
  the annual sd larger than \(\sqrt{P}\, s\), so the annualised Sharpe is overstated.
- Reading Sharpe as a risk measure. It says nothing about capacity or tail risk: selling out-of-the-money options
  has a superb Sharpe until the tail arrives.

### Follow-ups an interviewer asks next
- Standard error of an estimated Sharpe? (Per period about \(\sqrt{(1 + \text{SR}^2/2)/n}\) for i.i.d. normal
  returns; annualised, roughly \(1/\sqrt{\text{years}}\) when the Sharpe is small.)
- Annualising with AR(1) autocorrelation \(\phi\)? (The variance of a \(P\)-period sum is about
  \(P s^2 (1+\phi)/(1-\phi)\), so the factor is \(\sqrt{P(1-\phi)/(1+\phi)}\).)
- You tried 100 variations and report the best Sharpe. Is \(t = 2\) still the bar? (No: the best of 100 null
  strategies has \(t \approx 2.5\) on average.)
- Sharpe of two uncorrelated strategies with Sharpe 1 each, equal risk? (\(\sqrt{2}\).)
