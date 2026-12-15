// Owner: Ayoub — Part 1, Task 2.B: Iterative Dynamic Programming (Bottom-Up, tabulation)
//
// Model
//   State      : K[i][c] = best value using only the first i items, with capacity c.
//   Base case  : K[0][c] = 0 for every c            (no item -> value 0)
//   Recurrence : K[i][c] = K[i-1][c]                                  if w_i > c
//                K[i][c] = max( K[i-1][c] , K[i-1][c - w_i] + v_i )   otherwise
//   Answer     : K[n][W]
//
// Implementation choices
//   1. Values: row i only needs row i-1, so we keep ONE row best[0..W].
//      For each item we update c from W DOWN to w_i: best[c - w_i] then still holds
//      the value of row i-1 (item i not used yet), so each item is taken at most once.
//   2. Solution: to know WHICH items are taken we keep one bit per state,
//      take[i][c] = true if item i is taken in the optimum of K[i+1][c].
//      Bits cost n*(W+1)/8 bytes: 64 times less than a full table of long long values.
//   3. Reconstruction: start from (item n-1, capacity W) and go back;
//      if take[i][c], item i is in the solution and the capacity drops by w_i.
//
// Complexity
//   Time  : O(n * W)  -> pseudo-polynomial (depends on the VALUE of W)
//   Space : O(W) values + O(n * W) bits
#include <algorithm>
#include <new>
#include <vector>

#include "algorithms.hpp"

Result dp_bottomup(const Instance& in, const Limits& lim) {
    Result r;
    const int n = in.n;
    const long long W = in.W;

    // Memory needed: one row of values + the decision bits. Refuse before allocating.
    const long long bytes = (W + 1) * (long long)sizeof(long long)
                          + (long long)n * (W + 1) / 8;
    if (lim.too_big(bytes)) { r.status = "MEMOUT"; return r; }
    r.peak_bytes = bytes;

    try {
        std::vector<long long> best(W + 1, 0);                              // K[0][c] = 0
        std::vector<std::vector<bool>> take(n, std::vector<bool>(W + 1, false));

        // Fill the table item by item (row by row).
        for (int i = 0; i < n; ++i) {
            if (lim.expired()) { r.status = "TIMEOUT"; return r; }          // once per row
            const long long w = in.items[i].w;
            const long long v = in.items[i].v;
            for (long long c = W; c >= w; --c) {                            // downward: 0/1
                if (best[c - w] + v > best[c]) {                            // taking item i is better
                    best[c] = best[c - w] + v;
                    take[i][c] = true;
                }
            }
        }

        // Rebuild the chosen items from the decision bits.
        long long c = W;
        for (int i = n - 1; i >= 0; --i) {
            if (take[i][c]) {
                r.chosen.push_back(in.items[i].index);                      // dataset item_index
                c -= in.items[i].w;
            }
        }
        std::reverse(r.chosen.begin(), r.chosen.end());                     // ascending order

        r.value = (double)best[W];
    } catch (const std::bad_alloc&) {
        r = Result();
        r.status = "MEMOUT";                                                // the OS refused the memory
    }
    return r;
}
