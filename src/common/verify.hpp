// Owner: Ayoub. Checks that a Result is a valid solution of its instance.
#pragma once
#include <cmath>
#include <string>
#include <unordered_map>
#include <unordered_set>

#include "common/instance.hpp"
#include "common/result.hpp"

// Returns "" if valid, otherwise a short reason.
inline std::string verify(const Instance& in, const Result& r, bool fractional) {
    if (r.status != "OK") return "";  // nothing to check
    std::unordered_map<int, const Item*> by_index;
    for (const auto& it : in.items) by_index[it.index] = &it;

    if (fractional && r.fraction.size() != r.chosen.size())
        return "fraction size != chosen size";
    if (!fractional && !r.fraction.empty()) return "0/1 result must leave fraction empty";

    std::unordered_set<int> seen;
    double weight = 0, value = 0;
    for (size_t k = 0; k < r.chosen.size(); ++k) {
        auto f = by_index.find(r.chosen[k]);
        if (f == by_index.end()) return "unknown item index " + std::to_string(r.chosen[k]);
        if (!seen.insert(r.chosen[k]).second) return "item chosen twice";
        double part = fractional ? r.fraction[k] : 1.0;
        if (part < -1e-9 || part > 1 + 1e-9) return "fraction outside [0,1]";
        weight += part * f->second->w;
        value += part * f->second->v;
    }
    if (weight > in.W + 1e-6) return "weight " + std::to_string(weight) + " > W";
    if (std::fabs(value - r.value) > 1e-6 * std::max(1.0, std::fabs(value)))
        return "items sum to " + std::to_string(value) + " but value says " +
               std::to_string(r.value);
    return "";
}
