#include "../algorithms.hpp"
#include <algorithm>
#include <cstdint>
#include <limits>
#include <vector>

namespace {

// Sentinel values stored in memo table:
// UNVISITED: state (i, c) has not been computed yet
// COMPUTING: currently on the active recursion stack (used if aborted/unsettled)
constexpr long long UNVISITED = std::numeric_limits<long long>::min();
constexpr long long COMPUTING = std::numeric_limits<long long>::min() + 1;
constexpr long long NEG_INF   = std::numeric_limits<long long>::min() / 4;

struct TopDownSolver {
    const Instance& in;
    const Limits& lim;
    int n;
    long long W;
    std::size_t stride; // W + 1
    std::vector<long long> memo;
    std::uint64_t ops = 0;
    bool timed_out = false;

    TopDownSolver(const Instance& inst, const Limits& limits)
        : in(inst), lim(limits), n(inst.n), W(std::max<long long>(0, inst.W)),
          stride(static_cast<std::size_t>(W) + 1) {}

    std::size_t idx(int i, long long c) const {
        return static_cast<std::size_t>(i) * stride + static_cast<std::size_t>(c);
    }

    bool allocate_ok(long long& peak_bytes) {
        if (n <= 0 || W <= 0 || in.items.empty()) {
            peak_bytes = 0;
            return true;
        }
        std::size_t total_cells = static_cast<std::size_t>(n) * stride;
        if (total_cells / stride != static_cast<std::size_t>(n)) {
            return false; // overflow
        }
        long long bytes = static_cast<long long>(total_cells) * static_cast<long long>(sizeof(long long));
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

    long long dfs(int i, long long c) {
        if (((++ops) & 0xFFFFULL) == 0ULL && lim.expired()) {
            timed_out = true;
            return NEG_INF;
        }
        if (i >= n || c <= 0) {
            return 0;
        }

        std::size_t pos = idx(i, c);
        long long cur = memo[pos];
        if (cur != UNVISITED && cur != COMPUTING) {
            return cur;
        }

        memo[pos] = COMPUTING;

        // Option 1: skip item i
        long long best = dfs(i + 1, c);
        if (timed_out) {
            return NEG_INF;
        }

        // Option 2: take item i if it fits
        const Item& item = in.items[static_cast<std::size_t>(i)];
        if (item.w >= 0 && item.w <= c) {
            long long take_rest = dfs(i + 1, c - item.w);
            if (timed_out) {
                return NEG_INF;
            }
            if (take_rest > NEG_INF / 2) {
                long long take_val = item.v + take_rest;
                if (take_val > best) {
                    best = take_val;
                }
            }
        }

        memo[pos] = best;
        return best;
    }

    long long state_val(int i, long long c) const {
        if (i >= n || c <= 0) {
            return 0;
        }
        long long val = memo[idx(i, c)];
        return (val == UNVISITED || val == COMPUTING) ? 0 : val;
    }

    std::vector<int> reconstruct() const {
        std::vector<int> chosen;
        long long c = W;
        for (int i = 0; i < n && c > 0; ++i) {
            const Item& item = in.items[static_cast<std::size_t>(i)];
            long long skip_val = state_val(i + 1, c);
            long long cur_val  = state_val(i, c);
            if (item.w >= 0 && item.w <= c) {
                long long take_val = item.v + state_val(i + 1, c - item.w);
                if (cur_val == take_val && take_val > skip_val) {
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