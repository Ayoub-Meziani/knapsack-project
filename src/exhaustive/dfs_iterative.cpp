// Recherche exhaustive 0/1 - DFS iteratif avec pile explicite.
#include "../algorithms.hpp"

#include <cstddef>
#include <cstdint>
#include <vector>

namespace {

struct Frame {
    std::size_t depth;    // nombre d'objets deja decides
    long long w;
    long long v;
    std::uint64_t mask;   // bit i = objet in.items[i] pris
};

}  // namespace

Result dfs_iterative(const Instance& in, const Limits& lim) {
    Result r;
    const std::size_t n = in.items.size();

    // La pile contient au plus n+1 noeuds.
    const std::size_t bytes = (n + 1) * sizeof(Frame);
    if (lim.too_big(bytes)) {
        r.status = "MEMOUT";
        return r;
    }
    r.peak_bytes = bytes;

    std::vector<Frame> stack;
    stack.reserve(n + 1);
    stack.push_back({0, 0, 0, 0});

    long long best = 0;
    std::uint64_t best_mask = 0;
    std::uint64_t iterations = 0;

    while (!stack.empty()) {
        if ((++iterations & 0xFFFF) == 0 && lim.expired()) {
            r.status = "TIMEOUT";
            return r;
        }
        const Frame f = stack.back();
        stack.pop_back();

        if (f.depth == n) {
            if (f.w <= in.W && f.v > best) {
                best = f.v;
                best_mask = f.mask;
            }
            continue;
        }
        const std::size_t i = f.depth;
        const std::uint64_t bit = i < 64 ? (std::uint64_t{1} << i) : 0;
        // "Inclure" est empile d'abord pour que "exclure" soit explore en premier.
        stack.push_back({i + 1, f.w + in.items[i].w, f.v + in.items[i].v, f.mask | bit});
        stack.push_back({i + 1, f.w, f.v, f.mask});
    }

    r.value = best;
    for (std::size_t i = 0; i < n && i < 64; ++i) {
        if ((best_mask >> i) & 1) r.chosen.push_back(in.items[i].index);
    }
    return r;
}
