---
title: Quoting Against Informed Flow
difficulty: Medium
order: 5
minutes: 20
tags: adverse selection, bayes, market making
refs: MIT Quant Bible, §6.2 (Theory) and §6.3 (Cases); Glosten & Milgrom (1985), Bid, ask and transaction prices in a specialist market with heterogeneously informed traders, Journal of Financial Economics 14
---
An asset will turn out to be worth either `v_low` or `v_high`. You are the market maker, and you believe it is
the high value with probability `p_high`. You have to post a bid and an ask, and the next order to arrive is
for one unit:

- with probability `informed` it comes from a trader who **knows** the value: they buy if it is high and sell
  if it is low;
- otherwise it comes from a noise trader, who buys or sells with probability 1/2 each, whatever the value is.

You cannot tell which kind of trader you are facing. You only see "buy" or "sell". Competition pushes you to
quotes at which you expect to break even on each side: the **ask** is the expected value of the asset *given
that the order is a buy*, and the **bid** is the expected value *given that it is a sell*.

```
quotes(v_low: float, v_high: float, p_high: float, informed: float) -> list     # [bid, ask]
```

### Example
```
quotes(90, 110, 0.5, 0.3)  -> [97.0, 103.0]
quotes(90, 110, 0.3, 0.0)  -> [96.0, 96.0]      # nobody is informed: no spread, both quotes at the prior mean
quotes(90, 110, 0.3, 1.0)  -> [90.0, 110.0]     # everybody is informed: a sell means low, a buy means high
```

### Follow-up: learning from the tape
The value stays fixed while a sequence of orders arrives. Each order comes from a new trader, who is informed
with probability `informed` independently of the others and behaves as described above, whatever your quotes
are. `trades` is a string of `"B"` (a buy) and `"S"` (a sell) in time order.

```
belief_after(p_high: float, informed: float, trades: str) -> float     # P(value is high | the whole sequence)
```

```
belief_after(0.5, 0.3, "")    -> 0.5
belief_after(0.5, 0.3, "B")   -> 0.65
belief_after(0.5, 0.3, "BS")  -> 0.5
```

Your next market would then be `quotes(v_low, v_high, belief, informed)`.

### Constraints
- `v_low` \(<\) `v_high`, \(0 \le\) `p_high` \(\le 1\), \(0 \le\) `informed` \(\le 1\).
- When `p_high` is 0 or 1, `informed` \(< 1\) (otherwise one side could never trade and its quote is undefined).
- In `belief_after`, `informed` \(< 1\) and `trades` has at most 100 characters.
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you apply Bayes to the direction of the order? The spread is the gap between two conditional
  expectations, not a fee.
- Can you say what widens it: more informed flow, more at stake (\(V_H - V_L\)), more uncertainty in the prior?
- Do you see how beliefs update: toward the trade, by more when you are less sure, and a buy and a sell cancel?
