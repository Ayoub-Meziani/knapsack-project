// Owner: Ayoub. Shared by everyone - do not change without telling the group.
#pragma once
#include <string>
#include <vector>

// One item of an instance. `index` is the dataset's item_index (starts at 1):
// always report this value in Result::chosen, never the vector position.
struct Item {
    int index;
    long long w;   // weight
    long long v;   // value (profit)
};

struct Instance {
    std::string id;       // e.g. KB000001
    std::string family;   // e.g. uncorrelated, greedy_trap, ...
    int n = 0;            // number of items
    long long W = 0;      // capacity
    std::vector<Item> items;
};

// Folder name for a size, e.g. 10 -> "knapsack_n0010", 10000 -> "knapsack_n10000".
std::string size_folder(int n);

// Loads the instances of size n from <data_dir>/knapsack_nXXXX/.
//   per_family > 0 : keep only the first `per_family` instances of each family
//                    (10 families, so per_family = 10 gives 100 instances).
//   limit > 0      : keep at most `limit` instances in total.
// The selection is deterministic (file order), so every algorithm gets the same sample.
std::vector<Instance> load_instances(const std::string& data_dir, int n,
                                     int per_family = 0, int limit = 0);
