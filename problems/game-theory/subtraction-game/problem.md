---
title: Take-Away Games and Grundy Numbers
difficulty: Easy
order: 3
minutes: 15
tags: combinatorial games, sprague-grundy, nim
---
There are several heaps of tokens. Two players alternate; a move takes some tokens from **one** heap. The player
who cannot move (every heap is too small for any allowed move) **loses**. Both play perfectly.

In a **subtraction game** a move removes exactly \(s\) tokens from a heap, for some \(s\) in the list `moves`
(only if the heap has at least \(s\) tokens). With `moves = None` the game is ordinary **Nim**: any positive number
of tokens, up to the whole heap.

Every position \(x\) of a single heap has a **Grundy value**: the smallest non-negative integer that is not the
Grundy value of a position reachable in one move,

$$g(x) = \operatorname{mex}\{\, g(y) : y \text{ reachable from } x \,\},$$

so a heap from which no move is possible has value 0.

```
grundy(n: int, moves: list) -> int              # Grundy value of a single heap of n tokens
winning_move(heaps: list, moves: list) -> list  # [heap index, tokens to take], or None
```

`winning_move` returns a move after which the opponent, playing first, loses. If there are several, return the
one on the **smallest heap index**, and on that heap the **fewest tokens**. Return `None` if the player to move
loses whatever they do.

### Example
```
grundy(10, [1, 2, 3])            -> 2
grundy(7, [1, 3, 4])             -> 0
grundy(5, None)                  -> 5
winning_move([3, 4, 5], None)    -> [0, 2]          # leaves 1, 4, 5
winning_move([1, 2, 3], None)    -> None
winning_move([5, 6], [1, 2, 3])  -> [0, 3]          # leaves 2 and 6: values 2 and 2
```

### Constraints
- `moves` is `None` or a list of 1 to 6 distinct integers between 1 and 30.
- `grundy`: \(0 \le n \le 50{,}000\). `winning_move`: at most 6 heaps; with `moves = None` each heap has at most
  40 tokens, otherwise at most 50,000.
- Answers are integers (or `None`) and must match exactly.

### What the interviewer is probing
- Do you know why a position is lost exactly when its Grundy value is 0, and why a sum of games is lost exactly
  when the XOR of the Grundy values is 0?
- Can you turn that into a move: which heap to change and to what value?
- Do you notice that the Grundy values of a subtraction game are eventually periodic?
