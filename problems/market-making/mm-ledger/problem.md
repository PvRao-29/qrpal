---
title: The Market Maker's Ledger
difficulty: Easy
order: 2
minutes: 10
tags: market making, inventory, pnl
refs: MIT Quant Bible, §6.2 (Theory: current position) and §6.3 (Cases: case 1)
---
You are making markets in a contract that will settle at a value nobody knows yet. A customer trades against
your quotes a few times, then stops and asks: what is your position, what is your P&L if the contract settles at
90, and where do you break even? You are expected to answer from two running numbers, not by replaying the tape.

Each trade is `[side, price, qty]`, with `side` given from the **customer's** point of view:

- `"B"`: the customer **bought** `qty` contracts from you at `price` (you sold at your ask);
- `"S"`: the customer **sold** `qty` contracts to you at `price` (you bought at your bid).

```
settle(trades: list, value: float) -> list      # [position, cash, pnl]
```

- `position`: the number of contracts you hold after all the trades (negative means short). You start flat.
- `cash`: money received minus money paid. You start with 0.
- `pnl`: your total profit if every contract you hold or owe is settled at `value`.

With no trades the answer is `[0, 0, 0]`.

### Example
The customer buys at 86, buys at 91, sells at 85, buys at 93 and sells at 84, one contract each time.

```
trades = [["B", 86, 1], ["B", 91, 1], ["S", 85, 1], ["B", 93, 1], ["S", 84, 1]]
settle(trades, 90) -> [-1, 101, 11]
```

### Follow-up: breakeven, and leaning against your position
```
breakeven(trades: list) -> float
skewed_quote(theo: float, width: float, position: float, skew: float) -> list     # [bid, ask]
```

- `breakeven` is the settlement value at which `pnl` is exactly 0. Return `None` if the final position is 0
  (the P&L no longer depends on the value). Otherwise return the number even if it is negative or far from any
  traded price.
- `skewed_quote`: a market maker who is long would rather sell than buy more, so both quotes move down; when
  short, both move up. Return the bid and ask of a market whose width (ask minus bid) is `width` and whose
  centre is `theo - skew * position`.

```
breakeven(trades)                    -> 101.0
skewed_quote(100, 2, 0, 0.05)        -> [99.0, 101.0]
skewed_quote(0.50, 0.10, 20, 0.001)  -> [0.43, 0.53]    # long 20: the offer is only 3 cents above theo
```

### Constraints
- Up to \(10^4\) trades. Prices are \(\ge 0\), quantities are positive, `width` and `skew` are \(\ge 0\).
- Numbers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-6}\) near zero).

### What the interviewer is probing
- Do you keep cash and position as you go, and get the customer-side convention the right way round?
- Do you see that P&L is a straight line in the settlement value with slope equal to your position, so the
  breakeven is one division?
- Do you know which way to lean your quotes when you carry inventory, and why you would also move them toward
  the last trade?
