## Why this matters
A signal earns nothing until it becomes trades, and every trade happens in an order book, against someone who
chose to trade with you. Microstructure is where the three commonest backtest errors live: the price you assume
you get (the mid, when you can only buy at the ask), who fills you (fills are not a random sample), and what your
own size does to the price.

## From zero

**The book.** A limit order is a price and a size. It rests in the order book until someone trades with it or it
is cancelled. The highest resting buy price is the **best bid**; the lowest resting sell price is the **best ask**
(or offer). Their average is the **mid** and their difference is the **spread**. An order priced to trade at once
is *marketable*: it buys at the ask or sells at the bid. Example: 99 bid, offered at 101. The mid is 100 and the
spread is 2. Buy one lot and sell it straight back and you have lost 2, so each trade costs half the spread.

**What a trade cost.** The distance from a trade's price to the mid at the time is the half-spread the taker
paid; the distance to the mid a little later is the half-spread the maker kept. Doubled, they are the
**effective** and **realised** spreads. Example: a buy at 101, then a mid of 100.6: effective 2, realised 0.8.

**Fair value and edge.** A market maker posts both sides around a fair value, the *theo*. Sell above theo to
someone who knows no more than you do, and the gap is your expected profit, your *edge*. Example: a contract pays
the roll of one die, so theo is 3.5. Quote "3 at 4" (3 bid, offered at 4). A buyer pays 4 for something worth 3.5
on average, and you expect to make 0.5.

**Width is uncertainty.** The quotes must sit far enough from theo to cover what you do not know: the randomness
of the outcome and what the other side might know. For randomness the unit is the standard deviation. Variances
of independent pieces add, so the sd of a total grows like the square root of the number of pieces. Example: the
number of heads in 100 fair flips has mean 50, variance \(100 \times \tfrac14 = 25\) and sd 5. A market two sd
either side is 40 at 60.

**The ledger.** Every trade moves two numbers: your **position** (contracts held, negative if short) and your
**cash**. When a customer buys from you, you sell: position down by the quantity, cash up by price times
quantity. Marked at \(v\),

$$\text{pnl} = \text{cash} + \text{position} \times v.$$

Example: sell one die contract at 4, later buy one at 3. You are flat with cash \(+1\), locked in whatever the die
shows. Sell one at 4 and stop: position \(-1\), cash \(+4\), and if the die shows 6 you have made \(4 - 6 = -2\).

**Inventory.** A position is risk you did not choose. The response is to *skew*: when long, lower both quotes,
so that buyers find you attractive and sellers do not; when short, raise both.

**Adverse selection.** The customer decides whether to trade and which way. If some customers know more than
you, those who buy are disproportionately those who know the value is high. Example: an asset is worth 0 or
100 with equal probability, and you quote 50 at 50. If one trader in five knows the answer, that trader takes 50
from you every time and the other four cost you nothing, so you lose 10 a trade on average. To break even you
must earn 10 from each uninformed trader, which means quoting 40 at 60. A spread is not a fee. It is the price of
trading with people who may know more than you.

**The winner's curse** is the same idea from the bidder's side. A car is worth 0 or 100 to its owner, who knows
which. Bid 50, the average, and the owner accepts only when it is worth 0. Whenever an offer of yours is
accepted, ask what the acceptance tells you.

**Depth and the cost of size.** Behind the best quotes are more levels, and a large marketable order takes them in
turn: it "walks the book". Example: the mid is 100, with 100 lots offered at 101 and 100 more at 102. Buying 150
costs \((100 \times 101 + 50 \times 102)/150 = 101.33\) on average: 1.00 of half-spread, which every order
pays, and 0.33 of depth, which only size pays.

**Sizes carry information.** If the bid is much larger than the offer, the offer will probably go first and the
price will tick up. The **microprice** builds that in by weighting each price by the size on the *other* side.
Example: 99 bid for 900, 100 offered at 101, gives \((99 \times 100 + 101 \times 900)/1000 = 100.8\).

**Bounce and speed.** Trades print at the bid or the ask, so trade prices zigzag even when the mid has not
moved: returns from trade prices are negatively autocorrelated and look too volatile. And your own trading moves
the price: fast execution pays impact, slow execution lets the opportunity decay, so a strategy that works at
one size can fail at ten times that size.

## The moves
1. **Value first.** Work out the expected value and the standard deviation before you quote anything.
2. **Condition on the trade.** Ask who would trade with you at this price, and what their wanting to tells you.
3. **Keep the ledger.** Update position and cash after every trade.
4. **Move after every trade**: toward the trade (it is information) and against your inventory (it is risk).
5. **Split the costs**: half-spread on every trade, depth on large ones, impact against decay over time.
6. **Check the extremes**: nobody informed, everybody informed, a one-lot order.

## Worked example
"I will flip four fair coins and pay you 1 per head. Make me a market, 1 wide."

*Value.* The mean is 2 and the variance is \(4 \times \tfrac14 = 1\). Quote 1.5 at 2.5.

*The trade.* The customer buys at 2.5. Ledger: position \(-1\), cash \(+2.5\).

*What did that tell you?* If the customer knows nothing, you sold 0.5 above fair value. But suppose half of all
customers have peeked at the first coin, buying on a head and selling on a tail, while the rest trade at random.
Each kind buys half the time, so a buy is equally likely to have come from either. For a peeker who buys, the
value is \(1 + 3 \times \tfrac12 = 2.5\). For a random buyer it is still 2. So

$$E[\text{value} \mid \text{buy}] = \tfrac12 \times 2.5 + \tfrac12 \times 2 = 2.25.$$

Your edge on the sale was 0.25, not 0.5, and your fair value is now 2.25, not 2.

*The next market.* Centre it on the new fair value, then lean up a little further because you are short: say
1.9 at 2.9.

*Settlement.* The coins show three heads: P&L \(= 2.5 - 3 = -0.5\). A sale with positive expected value lost
money. Judge the decision, not the outcome.

## Common traps
- **Trading at the mid in a backtest.** You buy at the ask and sell at the bid. A small edge can be all spread.
- **Treating a fill as good news.** A resting order is filled when someone wants the other side, often just
  before the price moves through it.
- **Customer-side conventions.** "The customer buys" means you sold. Long means skew *down*.
- **Mean reversion in trade prices.** Check that it survives on mid prices before you believe it.

## Reading plan
1. MIT Quant Bible, §6.1 (What is Market Making?) and §6.2 (Theory): theoretical value, last price, position.
2. MIT Quant Bible, §6.3 (Cases): play Case 1 (Sports Betting) with a pen, keeping position and P&L yourself,
   then Case 2 (Country Population) and Case 3 (Trade or Tighten).
3. Max Dama on Automated Trading, §3.1 (Market Making and Betting): make a market on each question.
4. Zhou, ch. 4.5 (Expected Value, Variance & Covariance), "Sum of random variables".
5. Max Dama, §4.7 (Weighted Midpoint) and the Normalization paragraph of §4.8 (Toolbox).
6. Max Dama, §7 (Execution): 7.1 Liquidity Impact through 7.5 Capacity, then 7.7 (Extra: Measuring Impact).
7. Max Dama, §5.3 (Pitfalls: Adverse Selection) and §7.6 (Practical Transaction Costs).
8. Max Dama, §9 (Fix-it Game): play it with two friends and a deck of cards.

Then do the Easy problems, the Medium ones in order, and the drills. Keep the Hard ones for last.
