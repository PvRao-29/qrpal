// The glue between tests.py and the learner's code: the SpscQueue methods, called from one thread, and stress(),
// which runs a real producer thread and a real consumer thread through one queue.
#include "qrpal.hpp"
#include "solution.cpp"

namespace spsc_driver {
// Producer pushes 1, 2, ..., n (retrying while the queue is full); consumer pops n values and returns
// [count, sum, in_order]. The only correct result is [n, n(n+1)/2, true]. A broken queue must not hang the tests,
// so both loops give up after a deadline and the stress test then fails with whatever was counted.
std::tuple<long long, long long, bool> stress(long long n, std::size_t capacity) {
    SpscQueue q(capacity);
    std::atomic<bool> stop{false};
    std::exception_ptr failure[2];
    const auto deadline = std::chrono::steady_clock::now() + std::chrono::seconds(2);
    auto late = [&](unsigned& spins) {      // check the clock now and then while waiting
        if (++spins % 1024 == 0 && std::chrono::steady_clock::now() > deadline) stop = true;
        return stop.load(std::memory_order_relaxed);
    };
    long long count = 0, sum = 0;
    bool in_order = true;
    std::thread producer([&] {
        try {
            unsigned spins = 0;
            for (long long x = 1; x <= n;)
                if (q.try_push(x)) ++x;
                else if (late(spins)) return;
        } catch (...) {
            failure[0] = std::current_exception();
            stop = true;
        }
    });
    std::thread consumer([&] {
        try {
            unsigned spins = 0;
            while (count < n) {
                if (std::optional<long long> v = q.try_pop()) {
                    in_order = in_order && *v == count + 1;
                    ++count, sum += *v;
                } else if (late(spins)) {
                    return;
                }
            }
        } catch (...) {
            failure[1] = std::current_exception();
            stop = true;
        }
    });
    producer.join();
    consumer.join();
    for (const std::exception_ptr& e : failure)
        if (e) std::rethrow_exception(e);       // reported like any exception from the solution
    return {count, sum, in_order && count == n};
}
}  // namespace spsc_driver

int main(int argc, char** argv) {
    using qrpal::Args, qrpal::out;
    qrpal::Runner r;
    r.cls<SpscQueue>("SpscQueue",
        [](const Args& a) { return SpscQueue(a.get<std::size_t>(0)); },
        {
            {"try_push", [](SpscQueue& q, const Args& a) { return out(q.try_push(a.get<long long>(0))); }},
            {"try_pop", [](SpscQueue& q, const Args&) { return out(q.try_pop()); }},
            {"size", [](SpscQueue& q, const Args&) { return out(q.size()); }},
            {"empty", [](SpscQueue& q, const Args&) { return out(q.empty()); }},
            {"capacity", [](SpscQueue& q, const Args&) { return out(q.capacity()); }},
        });
    r.fn("stress", [](const Args& a) { return out(spsc_driver::stress(a.get<long long>(0), a.get<std::size_t>(1))); });
    return r.run(argc, argv);
}
