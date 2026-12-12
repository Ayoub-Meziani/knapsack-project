// Setup test only: takes no item. Lets everyone check that build + data + runner work.
#include "algorithms.hpp"

Result dummy(const Instance& in, const Limits& lim) {
    (void)in; (void)lim;
    Result r;
    r.value = 0;
    r.peak_bytes = 0;
    return r;
}
