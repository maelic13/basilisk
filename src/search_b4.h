#pragma once

// Quiescence's arithmetic, kept free of the kernel so that tests read it
// directly.

#include "move.h"
#include "search_types.h"

namespace b4 {

// A capture that finishes an exchange: it lands where the previous move did.
// A null move or the start of the line has no such square.
[[nodiscard]] inline bool is_recapture(Move m, Move previous) {
    return previous != MOVE_NONE && previous != MOVE_NULL && to_sq(m) == to_sq(previous);
}

// A fail high pulled toward the bound it proved: `weight` 1024ths of the value
// and the rest beta, so the result stays at or above beta. A decisive value is
// a proof and stays as it is.
[[nodiscard]] inline int fail_high_value(int value, int beta, int weight) {
    if (value <= beta || is_decisive(value))
        return value;
    return (weight * value + (1024 - weight) * beta) / 1024;
}


}  // namespace b4
