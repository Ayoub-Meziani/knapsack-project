// Owner: Member 4
#include "algorithms.hpp"

// TODO(Member 4): one helper greedy(in, order) used by the 3 strategies:
//   sort items by the rule, take whole items while they fit, then the fraction
//   (W - load) / w_i of the next item, then stop.
//   Fill r.chosen (item_index) AND r.fraction (1.0 or the partial part), r.value as double.
//   peak_bytes = size of the sorted index array.

Result greedy_value(const Instance& in, const Limits& lim) {   // highest value first
    (void)in; (void)lim; Result r; r.status = "TODO"; return r;
}
Result greedy_weight(const Instance& in, const Limits& lim) {  // lowest weight first
    (void)in; (void)lim; Result r; r.status = "TODO"; return r;
}
Result greedy_ratio(const Instance& in, const Limits& lim) {   // highest value/weight first
    (void)in; (void)lim; Result r; r.status = "TODO"; return r;
}
