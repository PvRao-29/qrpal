---
title: Order-Rate Throttle
difficulty: Medium
order: 6
minutes: 20
timeout: 10
language: cpp
tags: integer arithmetic, rate limiting
---
Trading venues limit how fast a session may send messages, and a strategy that sends faster gets its orders
rejected or its connection dropped. So every order gateway has a throttle in front of the wire, and it sits on the
hot path: it is asked "may I send this now?" before every single message. The standard design is a **token
bucket**: the bucket holds up to `capacity` tokens, refills continuously at `rate_per_sec` tokens per second, and a
message may go out only if it can take its tokens from the bucket. `capacity` is the burst you allow; the rate is
the long-run limit.

Implement one on nanosecond timestamps, with **integer arithmetic only**:

```cpp
class TokenBucket {
public:
    TokenBucket(long long capacity, long long rate_per_sec);   // full (capacity tokens) at time 0

    bool try_consume(long long now_ns, long long tokens);
        // refill up to now_ns; then, if the bucket holds at least `tokens`, remove them and return true;
        // otherwise return false and remove nothing
};
```

**The rules, exactly.**
- The bucket is full at time 0. Every call passes the current time `now_ns`, in nanoseconds since time 0; the times
  of successive calls never decrease.
- Between two calls, tokens accrue **continuously and exactly**: after \(\Delta\) nanoseconds the bucket has gained
  \(r \Delta / 10^9\) tokens, where \(r\) is `rate_per_sec`: a fraction in general. Nothing is lost to rounding:
  0.4 of a token now and 0.6 later make a whole token.
- The bucket never holds more than `capacity`. Tokens that would overflow it are lost (that is what limits the
  burst after an idle period).
- `try_consume` always refills first, even when it then returns false. `tokens` may be 0 (always true) or more
  than `capacity` (always false).

### Example

```cpp
TokenBucket b(1, 3);              // burst of 1, 3 tokens per second
b.try_consume(0, 1);              // true      the bucket starts full; now it is empty
b.try_consume(333333333, 1);      // false     3 * 0.333333333 = 0.999999999 tokens: not quite one
b.try_consume(333333334, 1);      // true      1.000000002 tokens, capped at the capacity of 1
b.try_consume(333333334, 1);      // false     empty again

TokenBucket c(1, 1);              // 1 token per second
c.try_consume(0, 1);              // true
c.try_consume(100000000, 1);      // false     0.1 of a token
// ... the same call every 100 ms ...
c.try_consume(900000000, 1);      // false     0.9 of a token
c.try_consume(1000000000, 1);     // true      exactly 1: ten refills of 0.1 add up to one token
```

The second example is the point of "integer arithmetic only". Store the level as a `double` and the ten refills
add up to 0.9999999999999999, so the last call fails. Store whole tokens and round each refill down, and the bucket
never refills at all.

### Follow-up: when can I send?
A strategy that is throttled wants to know how long to wait, instead of polling. Add:

```cpp
    long long available(long long now_ns);                          // whole tokens in the bucket at now_ns
                                                                    // (refill first, then round down)
    std::optional<long long> wait_ns(long long now_ns, long long tokens);
        // refill up to now_ns, then return the smallest d >= 0 such that try_consume(now_ns + d, tokens)
        // would succeed if nothing else happened first; std::nullopt if tokens > capacity
```

Neither removes tokens. For `TokenBucket b(1, 3)` that has just spent its token at time 0, `available(0)` is 0
and `wait_ns(0, 1)` is 333333334, the first whole nanosecond at which a token is there.

### Constraints
- \(1 \le\) `capacity` \(\le 10^9\), \(1 \le\) `rate_per_sec` \(\le 10^9\), \(0 \le\) `now_ns` \(\le 10^{18}\)
  (about 31 years), \(0 \le\) `tokens` \(\le 10^{18}\).
- Mind the products. A billion tokens per second (a byte-rate limit of 1 GB/s) times a 10-second idle gap is
  \(10^{19}\), which does not fit in a `long long` (the limit is about \(9.2 \times 10^{18}\)), and signed overflow
  is undefined behaviour, not a wrap-around you can test for afterwards. Clamp before you multiply, or use
  `__int128` (a GCC and Clang extension).
- Standard library only (`<optional>` for the follow-up). No floating point.

### What the interviewer is probing
- Can you keep fractional tokens exactly, with integers: what unit makes the refill a whole number?
- Do you see the overflow in `rate * elapsed` and in `tokens * scale`, and handle them before they happen?
- The cap: why tokens beyond the capacity must be thrown away, and what that does after an idle period.
- Do you get the boundaries right: exactly enough tokens succeeds, and the wait time rounds up, not down?
