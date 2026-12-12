// Owner: Ayoub. Every algorithm returns a Result.
#pragma once
#include <string>
#include <vector>

struct Result {
    // Best total value. double so fractional results fit (exact for our integer values).
    double value = 0;

    // Selected items, as dataset item_index values (start at 1), in any order.
    std::vector<int> chosen;

    // Fractional knapsack only: fraction[k] is the part taken of item chosen[k]
    // (1.0 = whole item). Leave EMPTY for 0/1 algorithms.
    std::vector<double> fraction;

    // Set by the runner, not by the algorithm.
    double ms = 0;

    // Size in bytes of the algorithm's main structure at its peak
    // (recursion depth x frame, stack, queue, DP table, memo...). Counted by the algorithm.
    long long peak_bytes = 0;

    // "OK", "TIMEOUT", "MEMOUT" or "TODO" (not implemented yet).
    std::string status = "OK";
};
