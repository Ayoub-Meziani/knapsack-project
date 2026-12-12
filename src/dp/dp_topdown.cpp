// Owner: Member 3
#include "algorithms.hpp"

// TODO(Member 3): K(i,c) = max(K(i+1,c), v_i + K(i+1,c-w_i)) if w_i <= c; K(n,c) = 0. Memo = table if (n+1)(W+1) fits lim.mem_bytes, else unordered_map. Rebuild: item i taken when K(i,c) != K(i+1,c).
Result dp_topdown(const Instance& in, const Limits& lim) {
    (void)in; (void)lim;
    Result r;
    r.status = "TODO";  // remove this line when implemented
    return r;
}
