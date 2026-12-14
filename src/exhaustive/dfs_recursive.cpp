// Recherche exhaustive 0/1 - DFS recursif (exclure puis inclure).
#include "../algorithms.hpp"

#include <cstddef>
#include <cstdint>

namespace {

struct Search {
    const Instance& in;
    const Limits& lim;
    const std::size_t n;
    long long best = 0;            // l'ensemble vide est toujours realisable
    std::uint64_t best_mask = 0;   // bit i = objet in.items[i] pris
    std::uint64_t calls = 0;
    bool timeout = false;

    void dfs(std::size_t i, long long w, long long v, std::uint64_t mask) {
        if (timeout) return;
        if ((++calls & 0xFFFF) == 0 && lim.expired()) {
            timeout = true;
            return;
        }
        if (i == n) {
            if (w <= in.W && v > best) {
                best = v;
                best_mask = mask;
            }
            return;
        }
        // Au-dela de 64 objets l'enumeration ne peut pas se terminer (TIMEOUT) :
        // on evite seulement un decalage indefini.
        const std::uint64_t bit = i < 64 ? (std::uint64_t{1} << i) : 0;
        dfs(i + 1, w, v, mask);
        dfs(i + 1, w + in.items[i].w, v + in.items[i].v, mask | bit);
    }
};

}  // namespace

Result dfs_recursive(const Instance& in, const Limits& lim) {
    Result r;
    const std::size_t n = in.items.size();

    // Estimation : n+1 cadres d'appel d'environ 64 octets (hypothese).
    r.peak_bytes = (n + 1) * 64;

    Search s{in, lim, n};
    s.dfs(0, 0, 0, 0);

    if (s.timeout) {
        r.status = "TIMEOUT";
        return r;
    }
    r.value = s.best;
    for (std::size_t i = 0; i < n && i < 64; ++i) {
        if ((s.best_mask >> i) & 1) r.chosen.push_back(in.items[i].index);
    }
    return r;
}
