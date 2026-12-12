// The 8 algorithms of the project + a dummy used to test the setup.
// Every algorithm has the same signature so the runner can call them all the same way.
// The runner measures time; the algorithm fills value, chosen, (fraction), peak_bytes, status.
#pragma once
#include "common/instance.hpp"
#include "common/limits.hpp"
#include "common/result.hpp"

// ---- Part 1, Task 1: exhaustive search (Member 2) -- src/exhaustive/
Result dfs_recursive(const Instance& in, const Limits& lim);
Result dfs_iterative(const Instance& in, const Limits& lim);
Result bfs(const Instance& in, const Limits& lim);

// ---- Part 1, Task 2: dynamic programming -- src/dp/
Result dp_topdown(const Instance& in, const Limits& lim);   // Member 3
Result dp_bottomup(const Instance& in, const Limits& lim);  // Ayoub

// ---- Part 2: fractional knapsack, greedy (Member 4) -- src/greedy/
Result greedy_value(const Instance& in, const Limits& lim);   // highest value first
Result greedy_weight(const Instance& in, const Limits& lim);  // lowest weight first
Result greedy_ratio(const Instance& in, const Limits& lim);   // highest value/weight first

// ---- Setup test only: takes nothing, value 0. Always valid.
Result dummy(const Instance& in, const Limits& lim);
