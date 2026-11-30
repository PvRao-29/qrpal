### The idea
Combining signals to maximise IC is regressing the return on the signals: the best linear predictor uses the
regression coefficients \(S^{-1}\mathrm{IC}\), and its correlation with the return is the square root of the
population \(R^2\). Correlation between signals is redundancy: two signals that say the same thing count once. And
a signal with no IC of its own can carry the noise of another, so subtracting it helps (a suppressor variable).

### Derivation
- \(\mathrm{Cov}(c, r) = w^\top\mathrm{IC}\), \(\mathrm{Var}(c) = w^\top Sw\), so \(\mathrm{IC}_c = w^\top\mathrm{IC}/\sqrt{w^\top Sw}\).
- Cauchy-Schwarz in the \(S\) inner product: \(w^\top\mathrm{IC} = \langle w, S^{-1}\mathrm{IC}\rangle_S \le
  \lVert w\rVert_S\,\lVert S^{-1}\mathrm{IC}\rVert_S\), with equality at \(w \propto S^{-1}\mathrm{IC}\). Hence
  \(\mathrm{IC}^* = \sqrt{\mathrm{IC}^\top S^{-1}\mathrm{IC}}\) and \(w = S^{-1}\mathrm{IC}/\mathrm{IC}^*\).
- Consistency: the matrix \(\begin{pmatrix}1 & \mathrm{IC}^\top\\ \mathrm{IC} & S\end{pmatrix}\) must be PSD; its
  determinant is \(\det S\,(1 - \mathrm{IC}^\top S^{-1}\mathrm{IC})\), so \(\mathrm{IC}^* \le 1\) is required.
- Two signals with equal IC \(a\) and correlation \(\rho\): \(\mathrm{IC}^* = a\sqrt{2/(1+\rho)}\). Two signals with ICs
  \(a, 0\): \(\mathrm{IC}^* = a/\sqrt{1 - \rho^2}\).

### Sanity checks
- Uncorrelated signals add in quadrature: 0.03 and 0.04 make 0.05.
- \(\rho = 1\) between two signals: no gain (and \(S\) is singular).
- Equal weights are optimal when the signals are exchangeable; otherwise they lose a little, as in the example
  (0.0402 against 0.0428).

### Usual mistakes
- Weighting by IC alone (\(w \propto \mathrm{IC}\)): right only for uncorrelated signals.
- Dropping a signal because its IC is zero.
- Plugging in estimated ICs and correlations as if exact: \(S^{-1}\) amplifies their noise, so in practice the
  weights are shrunk toward equal or IC-proportional weights.

### Follow-ups an interviewer asks next
- *How much does adding a signal help?* \(\mathrm{IC}_{new}^{*2} = \mathrm{IC}^{*2} + (\mathrm{IC}_{K+1} - c^\top S^{-1}\mathrm{IC})^2/(1 - c^\top S^{-1}c)\),
  with \(c\) its correlations with the old signals: only its partial correlation with the return counts.
- *IC to Sharpe?* The fundamental law: \(\mathrm{IR} \approx \mathrm{IC}\sqrt{\text{breadth}}\), times a transfer
  coefficient (see "The Transfer Coefficient").
- *Signals with different horizons?* Combine at a common horizon, after accounting for decay (see "Alpha Decay and
  the Holding Period").
