// qrpal.hpp: the C++ side of QRPal's test harness. One header: C++20, POSIX, nothing else.
//
// A problem's driver.cpp includes this file and then the learner's solution.cpp, registers the functions and
// classes the tests call, and returns Runner::run(argc, argv):
//
//     #include "qrpal.hpp"
//     #include "solution.cpp"
//
//     int main(int argc, char** argv) {
//         using qrpal::Args, qrpal::out, qrpal::none;
//         qrpal::Runner r;
//         r.fn("mid_price", [](const Args& a) { return out(mid_price(a.get<long long>(0), a.get<long long>(1))); });
//         r.cls<Counter>("Counter",
//             [](const Args& a) { return Counter(a.get<int>(0)); },
//             {
//                 {"add", [](Counter& c, const Args& a) { c.add(a.get<long long>(0)); return none(); }},
//                 {"total", [](Counter& c, const Args&) { return out(c.total()); }},
//             });
//         return r.run(argc, argv);
//     }
//
// engine/cpp.py builds the driver and runs `./run job.json out.jsonl`. The job has the format engine/harness.py
// reads: {"mode": "test" | "record" | "bench", "tests": [spec, ...], "budget": seconds, "max_single": seconds}.
//   test, record -> one JSON line per test with what the code returned ("got"). engine/cpp.py compares it with
//                   the expected value, so Python and C++ problems share one definition of "equal".
//   bench        -> one line per spec with the best time and the peak extra heap bytes of one run.
//
// Include this header from exactly one .cpp file: it replaces the global operator new / delete (to measure and
// cap heap use) and installs signal handlers (so a crash becomes the result of the test that caused it).
#pragma once

#include <algorithm>
#include <atomic>
#include <charconv>
#include <chrono>
#include <climits>
#include <cmath>
#include <concepts>
#include <csignal>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <exception>
#include <functional>
#include <iostream>
#include <map>
#include <memory>
#include <new>
#include <optional>
#include <stdexcept>
#include <streambuf>
#include <string>
#include <string_view>
#include <thread>
#include <tuple>
#include <type_traits>
#include <typeinfo>
#include <utility>
#include <vector>

#include <cxxabi.h>
#include <fcntl.h>
#include <sys/resource.h>
#include <unistd.h>
#if defined(__APPLE__)
#include <malloc/malloc.h>
#else
#include <malloc.h>
#endif

namespace qrpal {

// A problem with the tests or the driver (wrong argument type, unregistered function), not with the solution.
struct Error : std::runtime_error {
    using std::runtime_error::runtime_error;
};

// ============================================================================ crash-safe state
// Read by the allocation hooks, the signal handlers and the memory watchdog: plain globals, no allocation.
namespace detail {

inline std::atomic<long long> heap_live{0};       // bytes allocated through operator new and not yet freed
inline std::atomic<long long> heap_peak{0};       // high-water mark of heap_live
inline std::atomic<bool> heap_tracking{true};     // off only while the benchmark is timing
inline long long heap_cap = LLONG_MAX;            // bytes; set from QRPAL_MEM_MB in guard()
inline char mem_msg[128] = "Memory limit exceeded.";
inline int out_fd = -1;                           // out.jsonl
inline volatile std::sig_atomic_t cur_test = -1;  // index of the running test, -1 between tests
inline volatile std::sig_atomic_t cur_op = -1;    // index of the running op of a class test
inline const char* volatile cur_method = nullptr; // its method name
inline std::uintptr_t stack_end = 0;              // lowest address of the main thread's stack, approximately

// The last 2000 characters printed during a test, in a fixed array so that the crash handler can read them.
struct Tail : std::streambuf {
    static constexpr std::size_t N = 2000;
    char buf[2 * N];
    std::size_t len = 0;

    void add(const char* s, std::size_t n) {
        if (n > N) s += n - N, n = N;
        if (len + n > sizeof buf) {               // full: keep the newest N - n characters
            std::memmove(buf, buf + len - (N - n), N - n);
            len = N - n;
        }
        std::memcpy(buf + len, s, n);
        len += n;
    }
    std::string_view view() const { return len > N ? std::string_view(buf + len - N, N) : std::string_view(buf, len); }
    int_type overflow(int_type c) override {
        char ch = traits_type::to_char_type(c);
        if (!traits_type::eq_int_type(c, traits_type::eof())) add(&ch, 1);
        return traits_type::not_eof(c);
    }
    std::streamsize xsputn(const char* s, std::streamsize n) override { return add(s, (std::size_t)n), n; }
};
inline Tail tail;

inline void write_all(int fd, const char* p, std::size_t n) {
    while (n > 0) {
        ssize_t k = ::write(fd, p, n);
        if (k <= 0) return;
        p += k, n -= (std::size_t)k;
    }
}

// Report `msg` as the error of the running test and stop the process. Called from signal handlers, from inside
// operator new and from the watchdog thread, so it is async-signal-safe: a fixed buffer, write() and _exit().
[[noreturn]] inline void die(const char* msg) {
    static std::atomic_flag dying;                // clear until the first caller
    if (dying.test_and_set()) for (;;) pause();   // another thread is already reporting
    if (cur_test < 0 || out_fd < 0) {             // not inside a test: engine/cpp.py shows stderr
        write_all(2, msg, std::strlen(msg));
        write_all(2, "\n", 1);
        _exit(1);
    }
    static char line[16384];
    std::size_t n = 0;
    auto put = [&](const char* s) { while (*s && n + 16 < sizeof line) line[n++] = *s++; };
    auto num = [&](long v) {
        char digits[24];
        int k = 0;
        do digits[k++] = (char)('0' + v % 10); while (v /= 10);
        while (k > 0) line[n++] = digits[--k];
    };
    put("{\"i\":"), num(cur_test), put(",\"status\":\"error\",\"crash\":true,\"error\":\""), put(msg);
    if (cur_op >= 0) {
        put(" [while running op "), num(cur_op), put(": ");
        for (const char* m = cur_method; m && *m && n + 16 < sizeof line; ++m)
            line[n++] = (*m >= '0' && *m <= '9') || (*m >= 'A' && *m <= 'Z') || (*m >= 'a' && *m <= 'z') || *m == '_' ? *m : '?';
        put("]");
    }
    put("\",\"stdout\":\"");
    for (char ch : tail.view()) {                 // JSON-escape what the test printed
        unsigned char c = (unsigned char)ch;
        if (n + 16 > sizeof line) break;
        if (c == '"' || c == '\\') line[n++] = '\\', line[n++] = ch;
        else if (c == '\n') line[n++] = '\\', line[n++] = 'n';
        else if (c < 0x20) put("\\u00"), line[n++] = "0123456789abcdef"[c >> 4], line[n++] = "0123456789abcdef"[c & 15];
        else line[n++] = ch;
    }
    put("\"}\n");
    write_all(out_fd, line, n);
    _exit(0);
}

inline void on_signal(int sig, siginfo_t* info, void*) {
    auto addr = (std::uintptr_t)info->si_addr;
    // A fault just below the stack (macOS keeps a 56 MB guard region there) means the stack ran out.
    if ((sig == SIGSEGV || sig == SIGBUS) && addr < stack_end + (1u << 20) && addr + (64u << 20) >= stack_end)
        die("Stack overflow: recursion too deep? (A very large local array does this too.)");
    switch (sig) {
    case SIGSEGV:
        die("Segmentation fault: reading or writing memory you don't own "
            "(null or dangling pointer, out-of-range index on a raw array)");
    case SIGBUS:
        die("Bus error: reading or writing memory you don't own (dangling or misaligned pointer)");
    case SIGFPE:
        die("Arithmetic error: integer division by zero");
    case SIGABRT:
        die("Aborted: abort() was called, an assert() failed, or an exception was thrown where nothing can catch "
            "it (a noexcept function, a destructor, another thread)");
    case SIGXFSZ:
        die("Output limit exceeded: the program wrote more than 256 MB (printing inside a loop?)");
    default:      // SIGTRAP on arm64, SIGILL on x86: how the hardened standard library stops the program
        die("A standard-library safety check failed: most likely an out-of-range index or an invalid iterator on "
            "a std:: container (vector, array, string, span, deque), front() / back() / pop_back() on an empty "
            "one, or reading an empty std::optional");
    }
}

// Low priority, a memory cap, an output cap, and crash handlers that run on their own stack (so that a stack
// overflow can be reported too). The time limit is enforced by the parent process.
inline void guard() {
    if (nice(10) == -1) {}
    long mb = 2048;
    if (const char* e = std::getenv("QRPAL_MEM_MB"); e && std::atol(e) > 0) mb = std::atol(e);
    heap_cap = (long long)mb << 20;
    std::snprintf(mem_msg, sizeof mem_msg, "Memory limit exceeded (%ld MB). The run was stopped. "
                                           "Look for a structure that grows without bound.", mb);
    struct rlimit rl;
    std::uintptr_t stack_size = getrlimit(RLIMIT_STACK, &rl) == 0 && rl.rlim_cur != RLIM_INFINITY ? rl.rlim_cur : 8u << 20;
    char here;
    stack_end = (std::uintptr_t)&here - stack_size;
    rl.rlim_cur = rl.rlim_max = 256u << 20;
    setrlimit(RLIMIT_FSIZE, &rl);

    static char alt_stack[1 << 16];
    stack_t ss{};
    ss.ss_sp = alt_stack;
    ss.ss_size = sizeof alt_stack;
    sigaltstack(&ss, nullptr);
    struct sigaction sa{};
    sa.sa_sigaction = on_signal;
    sa.sa_flags = SA_SIGINFO | SA_ONSTACK;
    sigemptyset(&sa.sa_mask);
    for (int sig : {SIGSEGV, SIGBUS, SIGFPE, SIGABRT, SIGILL, SIGTRAP, SIGXFSZ}) sigaction(sig, &sa, nullptr);

    // The heap cap only sees operator new. This watchdog also catches malloc, mmap and friends, the way
    // engine/harness.py does for Python: stop when the resident set passes the same limit.
    std::thread([limit = heap_cap] {
        for (;;) {
            usleep(50000);
            struct rusage u;
            getrusage(RUSAGE_SELF, &u);
#if defined(__APPLE__)
            long long rss = u.ru_maxrss;               // bytes on macOS
#else
            long long rss = u.ru_maxrss * 1024LL;      // KiB on Linux
#endif
            if (rss > limit) die(mem_msg);
        }
    }).detach();
}

// ---- the global operator new / delete below all come through these two
inline std::size_t block_size(void* p) {
#if defined(__APPLE__)
    return malloc_size(p);
#else
    return malloc_usable_size(p);
#endif
}

inline void* allocate(std::size_t n, std::size_t align, bool nothrow) {
    bool tracking = heap_tracking.load(std::memory_order_relaxed);
    if (tracking && (n > (std::size_t)heap_cap || heap_live.load(std::memory_order_relaxed) + (long long)n > heap_cap))
        die(mem_msg);
    void* p = nullptr;
    if (align <= alignof(std::max_align_t)) p = std::malloc(n ? n : 1);
    else if (posix_memalign(&p, align, n ? n : 1) != 0) p = nullptr;
    if (!p) {
        if (nothrow) return nullptr;
        throw std::bad_alloc();
    }
    if (tracking) {
        long long now = heap_live.fetch_add((long long)block_size(p), std::memory_order_relaxed) + (long long)block_size(p);
        long long peak = heap_peak.load(std::memory_order_relaxed);
        while (now > peak && !heap_peak.compare_exchange_weak(peak, now, std::memory_order_relaxed)) {}
    }
    return p;
}

inline void release(void* p) noexcept {
    if (!p) return;
    if (heap_tracking.load(std::memory_order_relaxed)) heap_live.fetch_sub((long long)block_size(p), std::memory_order_relaxed);
    std::free(p);
}

}  // namespace detail

// ============================================================================ JSON

struct Json {
    enum Kind : unsigned char { Null, Bool, Int, Float, Str, Arr, Obj };
    Kind kind = Null;
    union {
        bool b;
        long long i = 0;      // Int: a whole number that fits in 64 bits
        double d;             // Float: any other number
    };
    std::string s;            // Str
    std::vector<Json> a;      // Arr: the items. Obj: key, value, key, value, ...

    double number() const { return kind == Int ? (double)i : d; }

    const Json* find(std::string_view key) const {
        for (std::size_t k = 0; kind == Obj && k + 1 < a.size(); k += 2)
            if (a[k].s == key) return &a[k + 1];
        return nullptr;
    }
    const Json& at(std::string_view key) const {
        if (const Json* v = find(key)) return *v;
        throw Error("the test spec has no '" + std::string(key) + "'");
    }

    static Json parse(const std::string& text);   // throws Error
};

namespace detail {

inline void append_utf8(std::string& s, unsigned c) {
    if (c < 0x80) s += (char)c;
    else if (c < 0x800) s += (char)(0xC0 | c >> 6), s += (char)(0x80 | (c & 0x3F));
    else if (c < 0x10000) s += (char)(0xE0 | c >> 12), s += (char)(0x80 | (c >> 6 & 0x3F)), s += (char)(0x80 | (c & 0x3F));
    else s += (char)(0xF0 | c >> 18), s += (char)(0x80 | (c >> 12 & 0x3F)), s += (char)(0x80 | (c >> 6 & 0x3F)), s += (char)(0x80 | (c & 0x3F));
}

// Recursive descent over NUL-terminated text. Also accepts the NaN / Infinity that Python's json module writes.
struct Parser {
    const char* p;
    const char* begin;

    [[noreturn]] void fail(const char* what) const {
        throw Error("invalid JSON at byte " + std::to_string(p - begin) + ": " + what);
    }
    void space() { while (*p == ' ' || *p == '\n' || *p == '\t' || *p == '\r') ++p; }
    bool eat(std::string_view word) {
        if (std::strncmp(p, word.data(), word.size()) != 0) return false;
        p += word.size();
        return true;
    }

    Json value() {
        Json j;
        space();
        if (*p == '[' || *p == '{') {
            j.kind = *p == '[' ? Json::Arr : Json::Obj;
            char close = *p++ == '[' ? ']' : '}';
            for (space(); *p != close; space()) {
                if (!j.a.empty() && *p++ != ',') fail("expected ','");
                if (j.kind == Json::Obj) {
                    space();
                    if (*p != '"') fail("expected a string key");
                    j.a.emplace_back().kind = Json::Str;
                    j.a.back().s = string();
                    space();
                    if (*p++ != ':') fail("expected ':'");
                }
                j.a.push_back(value());
            }
            ++p;
        } else if (*p == '"') {
            j.kind = Json::Str, j.s = string();
        } else if (eat("true")) {
            j.kind = Json::Bool, j.b = true;
        } else if (eat("false")) {
            j.kind = Json::Bool, j.b = false;
        } else if (eat("NaN")) {
            j.kind = Json::Float, j.d = NAN;
        } else if (!eat("null")) {
            number(j);
        }
        return j;
    }

    void number(Json& j) {
        const char* start = p;
        if (*p == '-') ++p;
        if (eat("Infinity")) {
            j.kind = Json::Float, j.d = *start == '-' ? -INFINITY : INFINITY;
            return;
        }
        const char* digits = p;
        bool whole = true;
        for (;; ++p) {
            if (*p >= '0' && *p <= '9') continue;
            if (*p != '.' && *p != 'e' && *p != 'E' && *p != '+' && *p != '-') break;
            whole = false;
        }
        if (p == digits) fail("expected a value");
        if (whole && std::from_chars(start, p, j.i).ec == std::errc()) {
            j.kind = Json::Int;
            return;
        }
        char* end = nullptr;      // a decimal, an exponent, or a whole number too big for 64 bits
        j.kind = Json::Float, j.d = std::strtod(start, &end);
        if (end != p) fail("malformed number");
    }

    unsigned hex4() {             // the four digits after \u; leaves p on the last one
        unsigned c = 0;
        for (int k = 0; k < 4; ++k) {
            char h = *++p;
            if (h >= '0' && h <= '9') c = c * 16 + (unsigned)(h - '0');
            else if (h >= 'a' && h <= 'f') c = c * 16 + (unsigned)(h - 'a' + 10);
            else if (h >= 'A' && h <= 'F') c = c * 16 + (unsigned)(h - 'A' + 10);
            else fail("bad \\u escape");
        }
        return c;
    }

    std::string string() {
        std::string s;
        for (++p; *p != '"'; ++p) {
            if (*p == '\0') fail("unterminated string");
            if (*p != '\\') {
                s += *p;
                continue;
            }
            switch (*++p) {
            case '\0': fail("unterminated string");
            case 'n': s += '\n'; break;
            case 't': s += '\t'; break;
            case 'r': s += '\r'; break;
            case 'b': s += '\b'; break;
            case 'f': s += '\f'; break;
            case 'u': {
                unsigned c = hex4();
                if (c >= 0xD800 && c < 0xDC00 && p[1] == '\\' && p[2] == 'u') {   // surrogate pair
                    p += 2;
                    c = 0x10000 + ((c - 0xD800) << 10) + ((hex4() - 0xDC00) & 0x3FF);
                }
                append_utf8(s, c);
                break;
            }
            default: s += *p;     // \" \\ \/
            }
        }
        ++p;
        return s;
    }
};

inline void write_string(std::string& s, std::string_view v) {
    s += '"';
    for (char ch : v) {
        unsigned char c = (unsigned char)ch;
        if (c == '"' || c == '\\') s += '\\', s += ch;
        else if (c == '\n') s += "\\n";
        else if (c == '\t') s += "\\t";
        else if (c == '\r') s += "\\r";
        else if (c < 0x20) s += "\\u00", s += "0123456789abcdef"[c >> 4], s += "0123456789abcdef"[c & 15];
        else s += ch;
    }
    s += '"';
}

template <std::integral T> void write_int(std::string& s, T v) {
    char buf[24];
    s.append(buf, std::to_chars(buf, buf + sizeof buf, v).ptr);
}

// 17 significant digits round-trip a double exactly. NaN and infinities become the strings the Python harness
// uses ("nan", "inf", "-inf"), and a whole value keeps its ".0" so that Python reads a float, not an int.
inline void write_double(std::string& s, double d) {
    if (std::isnan(d)) {
        s += "\"nan\"";
        return;
    }
    if (std::isinf(d)) {
        s += d > 0 ? "\"inf\"" : "\"-inf\"";
        return;
    }
    char buf[32];
    int n = std::snprintf(buf, sizeof buf, "%.17g", d);
    s.append(buf, (std::size_t)n);
    if (std::strspn(buf, "-0123456789") == (std::size_t)n) s += ".0";
}

inline void write_json(std::string& s, const Json& j) {
    switch (j.kind) {
    case Json::Null: s += "null"; break;
    case Json::Bool: s += j.b ? "true" : "false"; break;
    case Json::Int: write_int(s, j.i); break;
    case Json::Float: write_double(s, j.d); break;
    case Json::Str: write_string(s, j.s); break;
    default:
        s += j.kind == Json::Arr ? '[' : '{';
        for (std::size_t k = 0; k < j.a.size(); ++k) {
            if (k) s += j.kind == Json::Obj && k % 2 ? ':' : ',';
            write_json(s, j.a[k]);
        }
        s += j.kind == Json::Arr ? ']' : '}';
    }
}

// Type mismatch between a test argument and what the driver asked for. Callers prefix where it happened.
[[noreturn]] inline void mismatch(const std::string& want, const Json& got) {
    std::string text;
    write_json(text, got);
    if (text.size() > 60) text = text.substr(0, 60) + "...";
    throw Error(": expected " + want + ", got " + text);
}

}  // namespace detail

inline Json Json::parse(const std::string& text) {
    detail::Parser ps{text.c_str(), text.c_str()};
    Json j = ps.value();
    ps.space();
    if (*ps.p) ps.fail("unexpected text after the value");
    return j;
}

// ============================================================================ C++ values <-> JSON
// Codec<T>::read turns a JSON test argument into a T; Codec<T>::write appends a T to JSON text.
// To pass a struct of your own to or from a test, specialise qrpal::Codec for it in driver.cpp.

template <class T> struct Codec;

template <> struct Codec<bool> {
    static bool read(const Json& j) {
        if (j.kind != Json::Bool) detail::mismatch("true or false", j);
        return j.b;
    }
    static void write(std::string& s, bool v) { s += v ? "true" : "false"; }
};

template <> struct Codec<char> {      // a one-character string
    static char read(const Json& j) {
        if (j.kind != Json::Str || j.s.size() != 1) detail::mismatch("a one-character string", j);
        return j.s[0];
    }
    static void write(std::string& s, char v) { detail::write_string(s, std::string_view(&v, 1)); }
};

template <std::integral T> struct Codec<T> {
    static T read(const Json& j) {
        if (j.kind != Json::Int) detail::mismatch("an integer", j);
        if (!std::in_range<T>(j.i)) detail::mismatch("an integer that fits the parameter's type", j);
        return (T)j.i;
    }
    static void write(std::string& s, T v) { detail::write_int(s, v); }
};

template <std::floating_point T> struct Codec<T> {
    static T read(const Json& j) {
        if (j.kind != Json::Int && j.kind != Json::Float) detail::mismatch("a number", j);
        return (T)j.number();
    }
    static void write(std::string& s, T v) { detail::write_double(s, (double)v); }
};

template <> struct Codec<std::string> {
    static std::string read(const Json& j) {
        if (j.kind != Json::Str) detail::mismatch("a string", j);
        return j.s;
    }
    static void write(std::string& s, const std::string& v) { detail::write_string(s, v); }
};

template <> struct Codec<std::string_view> {
    static void write(std::string& s, std::string_view v) { detail::write_string(s, v); }
};

template <> struct Codec<std::nullopt_t> {
    static void write(std::string& s, std::nullopt_t) { s += "null"; }
};

template <> struct Codec<Json> {      // the raw value, for anything the other codecs don't cover
    static Json read(const Json& j) { return j; }
    static void write(std::string& s, const Json& v) { detail::write_json(s, v); }
};

template <class T> struct Codec<std::optional<T>> {     // null <-> empty
    static std::optional<T> read(const Json& j) {
        if (j.kind == Json::Null) return std::nullopt;
        return Codec<T>::read(j);
    }
    static void write(std::string& s, const std::optional<T>& v) {
        if (v) Codec<T>::write(s, *v);
        else s += "null";
    }
};

template <class T> struct Codec<std::vector<T>> {
    static std::vector<T> read(const Json& j) {
        if (j.kind != Json::Arr) detail::mismatch("a list", j);
        std::vector<T> v;
        v.reserve(j.a.size());
        for (std::size_t k = 0; k < j.a.size(); ++k) {
            try {
                v.push_back(Codec<T>::read(j.a[k]));
            } catch (const Error& e) {
                throw Error("[" + std::to_string(k) + "]" + e.what());
            }
        }
        return v;
    }
    static void write(std::string& s, const std::vector<T>& v) {
        s += '[';
        for (std::size_t k = 0; k < v.size(); ++k) {
            if (k) s += ',';
            Codec<T>::write(s, v[k]);
        }
        s += ']';
    }
};

template <class A, class B> struct Codec<std::pair<A, B>> {      // a 2-item list
    static std::pair<A, B> read(const Json& j) {
        if (j.kind != Json::Arr || j.a.size() != 2) detail::mismatch("a list of 2 items", j);
        return {Codec<A>::read(j.a[0]), Codec<B>::read(j.a[1])};
    }
    static void write(std::string& s, const std::pair<A, B>& v) {
        s += '[', Codec<A>::write(s, v.first), s += ',', Codec<B>::write(s, v.second), s += ']';
    }
};

template <class... T> struct Codec<std::tuple<T...>> {           // a list with one item per element
    static std::tuple<T...> read(const Json& j) {
        if (j.kind != Json::Arr || j.a.size() != sizeof...(T))
            detail::mismatch("a list of " + std::to_string(sizeof...(T)) + " items", j);
        std::size_t k = 0;
        return std::tuple<T...>{Codec<T>::read(j.a[k++])...};    // a braced list is evaluated left to right
    }
    static void write(std::string& s, const std::tuple<T...>& v) {
        s += '[';
        std::apply([&s](const T&... x) {
            std::size_t k = 0;
            ((s += k++ ? "," : "", Codec<T>::write(s, x)), ...);
        }, v);
        s += ']';
    }
};

template <class T> struct Codec<std::map<std::string, T>> {      // an object
    static std::map<std::string, T> read(const Json& j) {
        if (j.kind != Json::Obj) detail::mismatch("an object", j);
        std::map<std::string, T> m;
        for (std::size_t k = 0; k + 1 < j.a.size(); k += 2) m.insert_or_assign(j.a[k].s, Codec<T>::read(j.a[k + 1]));
        return m;
    }
    static void write(std::string& s, const std::map<std::string, T>& m) {
        s += '{';
        bool first = true;
        for (const auto& [key, value] : m) {
            if (!first) s += ',';
            first = false;
            detail::write_string(s, key), s += ':', Codec<T>::write(s, value);
        }
        s += '}';
    }
};

// The arguments of one call: a function test's args, a class test's init, or one op's arguments.
class Args {
public:
    Args(const Json& list, const std::string& callee) : list_(&list.a), callee_(&callee) {}

    std::size_t size() const { return list_->size(); }

    // Argument i converted to T. Throws qrpal::Error (reported as the test's error) if it is missing or has
    // the wrong type: that is a mistake in tests.py or driver.cpp, never in the solution.
    template <class T> std::remove_cvref_t<T> get(std::size_t i) const {
        if (i >= list_->size())
            throw Error("driver.cpp reads argument " + std::to_string(i) + " of " + *callee_ + ", but the test passes only " +
                        std::to_string(list_->size()));
        try {
            return Codec<std::remove_cvref_t<T>>::read((*list_)[i]);
        } catch (const Error& e) {
            throw Error("argument " + std::to_string(i) + e.what() + " (in a call to " + *callee_ + "; check tests.py and driver.cpp)");
        }
    }

private:
    const std::vector<Json>* list_;
    const std::string* callee_;
};

// A result as JSON text. Registered callbacks return out(value), or none() for a void function.
template <class T> std::string out(const T& value) {
    std::string s;
    Codec<T>::write(s, value);
    return s;
}
inline std::string out(const char* value) {
    std::string s;
    detail::write_string(s, value);
    return s;
}
inline std::string none() { return "null"; }

// ============================================================================ Runner

class Runner {
public:
    using Fn = std::function<std::string(const Args&)>;
    template <class C> using Method = std::function<std::string(C&, const Args&)>;

    // A function the tests call by name. The lambda converts the arguments, calls the solution, returns out(...).
    void fn(const std::string& name, Fn f) {
        fns_[name] = [f = std::move(f)](const Json& t) -> Call {
            Args a(t.at("args"), t.at("call").s);
            return [f, a](std::string* got) {
                std::string r = f(a);
                if (got) *got = std::move(r);
            };
        };
    }

    // Shorthand: pass the function itself and the arguments are converted from its signature, before the call.
    // Use it when the function takes a large input and has a benchmark: with the lambda form above, the
    // conversion (a copy of the input) is timed and counted as part of the solution.
    template <class R, class... A>
        requires (!std::is_invocable_v<R (*)(A...), const Args&>)      // that one is a callback: the overload above
    void fn(const std::string& name, R (*f)(A...)) {
        fns_[name] = [f](const Json& t) -> Call {
            Args a(t.at("args"), t.at("call").s);
            if (a.size() != sizeof...(A))
                throw Error(t.at("call").s + " takes " + std::to_string(sizeof...(A)) + " argument(s), but the test passes " +
                            std::to_string(a.size()));
            std::size_t k = 0;
            auto args = std::make_shared<std::tuple<std::remove_cvref_t<A>...>>(
                std::tuple<std::remove_cvref_t<A>...>{a.get<A>(k++)...});
            return [f, args](std::string* got) {
                if constexpr (std::is_void_v<R>) {
                    std::apply(f, *args);
                    if (got) *got = none();
                } else {
                    std::string r = out(std::apply(f, *args));
                    if (got) *got = std::move(r);
                }
            };
        };
    }

    // A class the tests drive: `make` builds one from the test's init arguments, `methods` maps each method
    // name to a lambda (C&, const Args&) -> out(...). Every test gets a fresh object.
    template <class C, class Make> void cls(const std::string& name, Make make, std::map<std::string, Method<C>> methods) {
        classes_[name] = [make, methods = std::move(methods)](const Json& t) -> Call {
            const std::string& cls_name = t.at("cls").s;
            const Json& init = t.at("init");
            const std::vector<Json>& ops = t.at("ops").a;
            std::vector<const Method<C>*> calls;      // resolved up front, so a benchmark times only the calls
            for (const Json& op : ops) {
                if (op.a.size() != 2 || op.a[0].kind != Json::Str) throw Error("each op must be [method, [arguments]]");
                auto it = methods.find(op.a[0].s);
                if (it == methods.end()) throw Error("'" + cls_name + "' has no method '" + op.a[0].s + "' registered in driver.cpp");
                calls.push_back(&it->second);
            }
            return [make, calls = std::move(calls), &cls_name, &init, &ops](std::string* got) {
                C object = make(Args(init, cls_name));
                for (std::size_t k = 0; k < ops.size(); ++k) {
                    detail::cur_method = ops[k].a[0].s.c_str();
                    detail::cur_op = (std::sig_atomic_t)k;
                    std::string r = (*calls[k])(object, Args(ops[k].a[1], ops[k].a[0].s));
                    if (got) *got += k ? "," + r : r;
                }
                detail::cur_op = -1;
            };
        };
    }

    // main() of a driver ends with `return r.run(argc, argv);`.
    int run(int argc, char** argv) {
        Json job;
        bool benchmark = false;
        try {
            if (argc != 3) throw Error("usage: run job.json out.jsonl   (engine/cpp.py runs this)");
            job = Json::parse(read_file(argv[1]));
            benchmark = job.at("mode").s == "bench";
            job.at("tests");
            detail::out_fd = ::open(argv[2], O_WRONLY | O_CREAT | O_TRUNC | O_APPEND, 0644);
            if (detail::out_fd < 0) throw Error(std::string("cannot write ") + argv[2]);
        } catch (const Error& e) {
            std::fprintf(stderr, "%s\n", e.what());
            return 2;
        }
        detail::guard();
        std::streambuf* cout_buf = std::cout.rdbuf(&detail::tail);     // prints go to the tail, not the terminal
        capture_stdio();
        const std::vector<Json>& tests = job.at("tests").a;
        if (benchmark) {
            detail::heap_tracking = false;
            const Json* budget = job.find("budget");
            const Json* max_single = job.find("max_single");
            auto deadline = Clock::now() + std::chrono::duration<double>(budget ? budget->number() : 20.0);
            for (std::size_t i = 0; i < tests.size() && Clock::now() < deadline; ++i)
                if (!bench(i, tests[i], max_single ? max_single->number() : 1.5)) break;
        } else {
            for (std::size_t i = 0; i < tests.size(); ++i) run_test(i, tests[i]);
        }
        std::cout.rdbuf(cout_buf);
        return 0;
    }

private:
    using Call = std::function<void(std::string* got)>;   // runs a spec once; appends its result(s) if asked
    using Clock = std::chrono::steady_clock;

    std::map<std::string, std::function<Call(const Json& spec)>> fns_, classes_;

    static std::string read_file(const char* path) {
        std::string text;
        std::FILE* f = std::fopen(path, "rb");
        if (!f) throw Error(std::string("cannot read ") + path);
        char chunk[1 << 16];
        for (std::size_t n; (n = std::fread(chunk, 1, sizeof chunk, f)) > 0;) text.append(chunk, n);
        std::fclose(f);
        return text;
    }

    // printf and puts write to the same tail as std::cout (which run() redirects with rdbuf).
    static void capture_stdio() {
        std::FILE* f = nullptr;
#if defined(__APPLE__)
        f = funopen(nullptr, nullptr, [](void*, const char* s, int n) { return detail::tail.add(s, (std::size_t)n), n; }, nullptr, nullptr);
#elif defined(__GLIBC__)
        cookie_io_functions_t io{};
        io.write = [](void*, const char* s, size_t n) { return detail::tail.add(s, n), (ssize_t)n; };
        f = fopencookie(nullptr, "w", io);
#endif
        if (!f) return;
        std::setvbuf(f, nullptr, _IONBF, 0);      // unbuffered: nothing is lost if the next line crashes
        stdout = f;
    }

    static std::string type_name(const std::type_info& type) {
        int status = 0;
        char* demangled = abi::__cxa_demangle(type.name(), nullptr, nullptr, &status);
        std::string name = status == 0 && demangled ? demangled : type.name();
        std::free(demangled);
        return name;
    }

    // Text for the exception being handled, "std::runtime_error: boom", plus the op of a class test it came from.
    static std::string describe_exception() {
        std::string where;
        if (detail::cur_op >= 0) where = " [while running op " + std::to_string(detail::cur_op) + ": " + detail::cur_method + "]";
        try {
            throw;
        } catch (const Error& e) {
            return e.what() + where;
        } catch (const std::exception& e) {
            std::string name = type_name(typeid(e));
            return (name == e.what() ? name : name + ": " + e.what()) + where;
        } catch (const char* text) {
            return std::string("exception (a string was thrown): ") + text + where;
        } catch (...) {
            const std::type_info* type = abi::__cxa_current_exception_type();
            return "exception of type " + (type ? type_name(*type) : std::string("unknown")) + " (not derived from std::exception)" + where;
        }
    }

    static bool is_json(const std::string& text) {
        try {
            Json::parse(text);
            return true;
        } catch (const Error&) {
            return false;
        }
    }

    Call build(const Json& t) const {
        bool is_class = t.at("kind").s == "class";
        const std::string& name = t.at(is_class ? "cls" : "call").s;
        const auto& table = is_class ? classes_ : fns_;
        auto it = table.find(name);
        if (it == table.end()) throw Error((is_class ? "class '" : "function '") + name + "' is not registered in driver.cpp");
        return it->second(t);
    }

    // test / record: {"i", "got", "ms", "stdout"}, or {"i", "status": "error", "error", ...} if it threw.
    // For a class test "got" lists the result of every op (on an error: of the ops that finished).
    void run_test(std::size_t i, const Json& t) const {
        bool is_class = t.at("kind").s == "class";
        std::string got, error;
        detail::tail.len = 0;
        detail::cur_test = (std::sig_atomic_t)i;
        auto t0 = Clock::now();
        try {
            build(t)(&got);
        } catch (...) {
            error = describe_exception();
        }
        double ms = std::chrono::duration<double, std::milli>(Clock::now() - t0).count();
        std::cout.flush();
        detail::cur_op = -1;
        detail::cur_test = -1;
        if (is_class) got = "[" + got + "]";
        if (!is_json(got)) {      // only possible if a driver callback returned raw text instead of out(...)
            if (error.empty()) error = "driver.cpp returned a result that is not JSON: wrap every return value in out(...)";
            got = "null";
        }
        std::string line = "{\"i\":" + std::to_string(i);
        if (!error.empty()) line += ",\"status\":\"error\",\"error\":", detail::write_string(line, error);
        if (error.empty() || is_class) line += ",\"got\":" + got;
        char ms_text[32];
        std::snprintf(ms_text, sizeof ms_text, "%.3f", ms);
        line += ",\"ms\":", line += ms_text;
        line += ",\"stdout\":", detail::write_string(line, detail::tail.view()), line += "}\n";
        detail::write_all(detail::out_fd, line.data(), line.size());
    }

    static double seconds(const Call& go, long reps) {
        auto t0 = Clock::now();
        for (long k = 0; k < reps; ++k) go(nullptr);
        return std::chrono::duration<double>(Clock::now() - t0).count() / (double)reps;
    }

    // bench: {"i", "n", "time", "mem", "status": "ok"}, like bench() in engine/harness.py. Returns false when
    // the sizes should stop growing (an error, or one run already slower than max_single).
    bool bench(std::size_t i, const Json& t, double max_single) const {
        std::string line = "{\"i\":" + std::to_string(i) + ",\"n\":";
        if (const Json* n = t.find("n")) detail::write_json(line, *n);
        else line += "null";
        double best = 0;
        std::string error;
        detail::tail.len = 0;
        detail::cur_test = (std::sig_atomic_t)i;
        try {
            // space: peak extra heap bytes during one run. It goes first so that the heap cap stops a runaway
            // solution before it is run again and again for timing.
            Call go = build(t);
            detail::heap_live = 0, detail::heap_peak = 0, detail::heap_tracking = true;
            go(nullptr);
            detail::heap_tracking = false;
            long long mem = detail::heap_peak;
            // time: best of several samples; a small input repeats until a sample takes about 0.1 s.
            go = build(t);
            double first = seconds(go, 1);
            best = first;
            long reps = first < 0.05 ? std::max(1L, (long)(0.1 / std::max(first, 1e-7))) : 1;
            for (int round = 0; round < (first < 0.6 ? 3 : 1); ++round) {
                go = build(t);
                best = std::min(best, seconds(go, reps));
            }
            line += ",\"time\":", detail::write_double(line, best);
            line += ",\"mem\":" + std::to_string(mem) + ",\"status\":\"ok\"}\n";
        } catch (...) {
            detail::heap_tracking = false;
            error = describe_exception();
            line += ",\"status\":\"error\",\"error\":", detail::write_string(line, error), line += "}\n";
        }
        detail::cur_op = -1;
        detail::cur_test = -1;
        detail::write_all(detail::out_fd, line.data(), line.size());
        return error.empty() && best <= max_single;
    }
};

}  // namespace qrpal

// ============================================================================ heap accounting
// Every form of the global operator new / delete, routed through the counters above. Sizes come from the
// allocator (malloc_size / malloc_usable_size), so the sized and unsized deletes agree.

void* operator new(std::size_t n) { return qrpal::detail::allocate(n, 1, false); }
void* operator new[](std::size_t n) { return qrpal::detail::allocate(n, 1, false); }
void* operator new(std::size_t n, const std::nothrow_t&) noexcept { return qrpal::detail::allocate(n, 1, true); }
void* operator new[](std::size_t n, const std::nothrow_t&) noexcept { return qrpal::detail::allocate(n, 1, true); }
void* operator new(std::size_t n, std::align_val_t a) { return qrpal::detail::allocate(n, (std::size_t)a, false); }
void* operator new[](std::size_t n, std::align_val_t a) { return qrpal::detail::allocate(n, (std::size_t)a, false); }
void* operator new(std::size_t n, std::align_val_t a, const std::nothrow_t&) noexcept { return qrpal::detail::allocate(n, (std::size_t)a, true); }
void* operator new[](std::size_t n, std::align_val_t a, const std::nothrow_t&) noexcept { return qrpal::detail::allocate(n, (std::size_t)a, true); }

void operator delete(void* p) noexcept { qrpal::detail::release(p); }
void operator delete[](void* p) noexcept { qrpal::detail::release(p); }
void operator delete(void* p, std::size_t) noexcept { qrpal::detail::release(p); }
void operator delete[](void* p, std::size_t) noexcept { qrpal::detail::release(p); }
void operator delete(void* p, std::align_val_t) noexcept { qrpal::detail::release(p); }
void operator delete[](void* p, std::align_val_t) noexcept { qrpal::detail::release(p); }
void operator delete(void* p, std::size_t, std::align_val_t) noexcept { qrpal::detail::release(p); }
void operator delete[](void* p, std::size_t, std::align_val_t) noexcept { qrpal::detail::release(p); }
void operator delete(void* p, const std::nothrow_t&) noexcept { qrpal::detail::release(p); }
void operator delete[](void* p, const std::nothrow_t&) noexcept { qrpal::detail::release(p); }
void operator delete(void* p, std::align_val_t, const std::nothrow_t&) noexcept { qrpal::detail::release(p); }
void operator delete[](void* p, std::align_val_t, const std::nothrow_t&) noexcept { qrpal::detail::release(p); }
