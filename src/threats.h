#pragma once

// The squares the side not to move attacks, by the cheapest attacker class,
// for ordering quiet moves: leaving a square a lesser piece attacks is an
// escape, stepping onto one walks into a threat.

#include "board.h"
#include "types.h"

struct Threats {
    Bitboard by_pawn  = 0;  // pawn attacks
    Bitboard by_minor = 0;  // knight and bishop attacks, plus by_pawn
    Bitboard by_rook  = 0;  // rook attacks, plus by_minor
    Bitboard all      = 0;  // every attack, queen and king included
};

// The attacks of ~us. Sliders see through the full occupancy.
[[nodiscard]] Threats threats_against(const Board& b, Color us);
