### The idea
Each neutrality condition is one linear equation in the positions. Scaling the shorts by \(k\) moves the net exposure
along a line, so one condition fixes \(k\). Meeting \(m\) conditions at once needs \(m\) free amounts: with two
hedge instruments, two equations in two unknowns.

### Derivation
- Dollar: \(L + kS = 0\), \(L = \sum_{w_i > 0} w_i\), \(S = \sum_{w_i < 0} w_i\), so \(k = -L/S\).
- Beta: \(B_L + kB_S = 0\) with \(B_L = \sum_{w_i>0} w_i\beta_i\), \(B_S = \sum_{w_i<0} w_i\beta_i\), so \(k = -B_L/B_S\),
  valid only when it is positive (shorting a negative-beta stock raises the book's beta, and no amount of it
  hedges a long book).
- Two hedges: \(h_1 + h_2 = -\sum w\), \(b_1h_1 + b_2h_2 = -\sum w\beta\). Subtract \(b_2\) times the first:
  \(h_1 = (b_2\sum w - \sum w\beta)/(b_1 - b_2)\), \(h_2 = -\sum w - h_1\). Singular when \(b_1 = b_2\).

### Sanity checks
- Equal betas everywhere: beta-neutral and dollar-neutral are the same book.
- Example: net dollars \(-20\), net beta \(36\). With an index future (\(b_1 = 1\)) and cash (\(b_2 = 0\)): sell $36 of
  futures to kill the beta, then put $56 in cash to balance the dollars.

### Usual mistakes
- Assuming a beta-neutral book is dollar-neutral (or the reverse).
- Scaling the longs too, or scaling each short by a different factor (that changes the bet, not just its hedge).
- Not checking the sign of \(k\).

### Follow-ups an interviewer asks next
- *Which neutrality do you want?* Beta (or factor) neutrality removes the market bet; dollar neutrality matters
  for financing and for a "self-funding" book, but leaves a beta bet if the legs' betas differ.
- *Where do the betas come from?* A regression on past returns (see "Which Way to Regress" for the direction), with
  estimation error that leaves some exposure.
- *More factors?* Neutrality to \(K\) factors is \(K\) equations; with more names than factors, take the projection
  of the alpha off the exposures (see "Neutralising Against Factors").
