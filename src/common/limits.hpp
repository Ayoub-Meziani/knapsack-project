// Owner: Ayoub. Time and memory limits passed to every algorithm.
#pragma once
#include <chrono>

struct Limits {
    std::chrono::steady_clock::time_point deadline;
    long long mem_bytes;  // budget for the algorithm's main structure

    // Cheap enough to call often, but call it every ~65 536 nodes/calls, not on every step:
    //   if ((++counter & 0xFFFF) == 0 && lim.expired()) { r.status = "TIMEOUT"; return r; }
    bool expired() const { return std::chrono::steady_clock::now() > deadline; }

    // Before a big allocation: if (lim.too_big(bytes)) { r.status = "MEMOUT"; return r; }
    bool too_big(long long bytes) const { return bytes > mem_bytes; }
};

inline Limits make_limits(double timeout_s, long long mem_mb) {
    Limits l;
    l.deadline = std::chrono::steady_clock::now() +
                 std::chrono::microseconds((long long)(timeout_s * 1e6));
    l.mem_bytes = mem_mb * 1024LL * 1024LL;
    return l;
}
