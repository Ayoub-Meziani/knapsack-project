// Recherche exhaustive 0/1 - BFS iteratif, niveau par niveau.
#include "../algorithms.hpp"

#include <cmath>
#include <cstddef>
#include <cstdint>
#include <new>
#include <vector>

namespace {

struct Node {
    long long w;
    long long v;
    std::uint64_t mask;  
};

}  
Result bfs(const Instance& in, const Limits& lim) {
    Result r;
    const std::size_t n = in.items.size();

    
    if (n >= 58) {
        r.status = "MEMOUT";
        return r;
    }

    
    const double bytes = std::ldexp(static_cast<double>(sizeof(Node)), static_cast<int>(n));
    if (lim.too_big(bytes)) {
        r.status = "MEMOUT";
        return r;
    }
    const std::size_t leaves = std::size_t{1} << n;
    const std::size_t exact_bytes = leaves * sizeof(Node);

    std::vector<Node> level;
    try {
        level.reserve(leaves);
    } catch (const std::bad_alloc&) {
        r.status = "MEMOUT";
        return r;
    }
    r.peak_bytes = exact_bytes;
    level.push_back({0, 0, 0});   

    std::uint64_t iterations = 0;
    for (std::size_t i = 0; i < n; ++i) {
        const std::uint64_t bit = std::uint64_t{1} << i;
        const std::size_t count = level.size();
        for (std::size_t j = 0; j < count; ++j) {
            if ((++iterations & 0xFFFF) == 0 && lim.expired()) {
                r.status = "TIMEOUT";
                return r;
            }
            const Node p = level[j];
            level.push_back({p.w + in.items[i].w, p.v + in.items[i].v, p.mask | bit});
        }
    }

    long long best = 0;
    std::uint64_t best_mask = 0;
    for (const Node& node : level) {
        if ((++iterations & 0xFFFF) == 0 && lim.expired()) {
            r.status = "TIMEOUT";
            return r;
        }
        if (node.w <= in.W && node.v > best) {
            best = node.v;
            best_mask = node.mask;
        }
    }

    r.value = best;
    for (std::size_t i = 0; i < n; ++i) {
        if ((best_mask >> i) & 1) r.chosen.push_back(in.items[i].index);
    }
    return r;
}