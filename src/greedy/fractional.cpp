// Owner: Member 4 (implemented by Ayoub, lead) — Part 2: Fractional Knapsack, greedy strategies
//
// Principle
//   Sort the items by a selection rule, take whole items while they fit, then take
//   the fraction of the next item that exactly fills the knapsack, and stop.
// Strategies
//   1. greedy_value  : highest value first
//   2. greedy_weight : lowest weight first
//   3. greedy_ratio  : highest value/weight ratio first  -> optimal for the fractional problem
// Why the ratio rule is optimal (exchange argument)
//   If an optimal solution used weight of an item with a lower ratio while a higher-ratio item
//   is not fully taken, swapping that weight for the higher-ratio item never decreases the value.
//   Repeating the swap gives the greedy solution, so the greedy solution is optimal.
//   Rules 1 and 2 have no such argument: a heavy valuable item or many light useless items can fool them.
// Complexity
//   Time  : O(n log n) for the sort + O(n) for the scan
//   Space : O(n) for the sorted index array
#include <algorithm>
#include <numeric>
#include <vector>

#include "algorithms.hpp"

namespace {

enum class Rule { Value, Weight, Ratio };

// True if item a must be considered before item b under the given rule.
bool before(const Item& a, const Item& b, Rule rule) {
    switch (rule) {
        case Rule::Value:
            if (a.v != b.v) return a.v > b.v;
            break;
        case Rule::Weight:
            if (a.w != b.w) return a.w < b.w;
            break;
        case Rule::Ratio: {
            // v_a / w_a > v_b / w_b  <=>  v_a * w_b > v_b * w_a  (exact, no division)
            const __int128 left  = (__int128)a.v * b.w;
            const __int128 right = (__int128)b.v * a.w;
            if (left != right) return left > right;
            break;
        }
    }
    return a.index < b.index;  // ties: smaller index first, so results are deterministic
}

Result greedy(const Instance& in, Rule rule) {
    Result r;

    // 1. Order the items by the rule (we sort indices, the instance stays unchanged).
    std::vector<int> order(in.n);
    std::iota(order.begin(), order.end(), 0);
    std::sort(order.begin(), order.end(),
              [&](int a, int b) { return before(in.items[a], in.items[b], rule); });
    r.peak_bytes = (long long)order.size() * (long long)sizeof(int);

    // 2. Fill the knapsack.
    long long load = 0;
    for (int k : order) {
        const Item& it = in.items[k];
        if (load + it.w <= in.W) {                 // the whole item fits
            load += it.w;
            r.value += (double)it.v;
            r.chosen.push_back(it.index);
            r.fraction.push_back(1.0);
        } else {                                   // take the part that fills the knapsack, then stop
            const long long room = in.W - load;
            if (room > 0) {
                const double f = (double)room / (double)it.w;
                r.value += f * (double)it.v;
                r.chosen.push_back(it.index);
                r.fraction.push_back(f);
            }
            break;
        }
    }
    return r;
}

}  // namespace

Result greedy_value(const Instance& in, const Limits&)  { return greedy(in, Rule::Value); }
Result greedy_weight(const Instance& in, const Limits&) { return greedy(in, Rule::Weight); }
Result greedy_ratio(const Instance& in, const Limits&)  { return greedy(in, Rule::Ratio); }
