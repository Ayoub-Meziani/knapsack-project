#include "../algorithms.hpp"
#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <limits>
#include <new>
#include <vector>

namespace {

// UNVISITED: state (i, c) has not been computed yet.
// NEG_INF: signal value returned when the time limit is reached.
constexpr long long UNVISITED = std::numeric_limits<long long>::min();
constexpr long long NEG_INF   = std::numeric_limits<long long>::min() / 4;

struct TopDownSolver {
    const Instance& in;
    const Limits& lim;
    int n;
    long long W;
    std::size_t stride; // W + 1 (one row of the memo table)
    std::vector<long long> memo; // flat table, n rows x (W+1) columns
    std::uint64_t ops = 0;
    bool timed_out = false;

    TopDownSolver(const Instance& inst, const Limits& limits)
        : in(inst), lim(limits), n(inst.n), W(std::max<long long>(0, inst.W)),
          stride(static_cast<std::size_t>(W) + 1) {}

    std::size_t idx(int i, long long c) const {
        return static_cast<std::size_t>(i) * stride + static_cast<std::size_t>(c);
    }

    // Allocates the full memo table. Returns false -> MEMOUT.
    bool allocate_ok(long long& peak_bytes) {
        if (n <= 0 || W <= 0 || in.items.empty()) {
            peak_bytes = 0;
            return true;
        }
        std::size_t total_cells = static_cast<std::size_t>(n) * stride;
        if (total_cells / stride != static_cast<std::size_t>(n)) {
            return false; // size_t overflow
        }
        long long bytes = static_cast<long long>(total_cells) *
                          static_cast<long long>(sizeof(long long));
        if (lim.too_big(bytes)) {
            return false;
        }
        try {
            memo.assign(total_cells, UNVISITED);
        } catch (const std::bad_alloc&) {
            return false;
        }
        peak_bytes = bytes;
        return true;
    }

    // F(i, c): best value using items i..n-1 with remaining capacity c.
    long long dfs(int i, long long c) {
        // Check the clock only every 65536 calls to keep the overhead low.
        if (((++ops) & 0xFFFFULL) == 0ULL && lim.expired()) {
            timed_out = true;
            return NEG_INF;
        }
        // Base cases: no items left or no capacity left.
        if (i >= n || c <= 0) {
            return 0;
        }

        const std::size_t pos = idx(i, c);
        if (memo[pos] != UNVISITED) {
            return memo[pos]; // already computed: this is the memoization
        }

        // Option 1: skip item i
        long long best = dfs(i + 1, c);
        if (timed_out) return NEG_INF;

        // Option 2: take item i if it fits
        const Item& item = in.items[static_cast<std::size_t>(i)];
        if (item.w >= 0 && item.w <= c) {
            long long take_rest = dfs(i + 1, c - item.w);
            if (timed_out) return NEG_INF;
            best = std::max(best, item.v + take_rest);
        }

        memo[pos] = best;
        return best;
    }

    // Value of a state that was already visited (base cases give 0).
    long long state_val(int i, long long c) const {
        if (i >= n || c <= 0) return 0;
        return memo[idx(i, c)];
    }

    // Walk from (0, W): take item i only if taking it is strictly better
    // than skipping it. On ties we skip (so the result is deterministic).
    // Every state read here was visited by dfs, because dfs from (i, c)
    // always explores both (i+1, c) and (i+1, c - w_i) when the item fits.
    std::vector<int> reconstruct() const {
        std::vector<int> chosen;
        long long c = W;
        for (int i = 0; i < n && c > 0; ++i) {
            const Item& item = in.items[static_cast<std::size_t>(i)];
            if (item.w >= 0 && item.w <= c) {
                long long skip_val = state_val(i + 1, c);
                long long take_val = item.v + state_val(i + 1, c - item.w);
                if (take_val > skip_val) {
                    chosen.push_back(item.index);
                    c -= item.w;
                }
            }
        }
        return chosen;
    }
};

} // namespace

Result dp_topdown(const Instance& in, const Limits& lim) {
    Result r;
    r.fraction.clear();

    TopDownSolver solver(in, lim);
    long long peak = 0;
    if (!solver.allocate_ok(peak)) {
        r.status = "MEMOUT";
        r.peak_bytes = 0;
        return r;
    }
    r.peak_bytes = peak;

    if (in.n <= 0 || in.W <= 0 || in.items.empty()) {
        r.value = 0.0;
        r.status = lim.expired() ? "TIMEOUT" : "OK";
        return r;
    }

    long long best = solver.dfs(0, solver.W);
    if (solver.timed_out || lim.expired()) {
        r.status = "TIMEOUT";
        return r;
    }

    r.value = static_cast<double>(best);
    r.chosen = solver.reconstruct();
    r.status = "OK";
    return r;
}