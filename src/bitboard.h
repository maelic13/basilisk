#pragma once

#include "types.h"

#include <bit>
#include <cassert>

// ---- Bit intrinsics ----
// <bit>'s portable functions compile to the machine's own instructions. An
// empty bitboard has no lowest or highest square and SQ_NONE cannot be shifted
// by; debug builds assert both.
[[nodiscard]] inline constexpr int lsb(Bitboard b) {
    assert(b && "lsb() on an empty bitboard");
    return std::countr_zero(b);
}
[[nodiscard]] inline constexpr int msb(Bitboard b) {
    assert(b && "msb() on an empty bitboard");
    return 63 - std::countl_zero(b);
}

inline constexpr int pop_lsb(Bitboard& b) { int s = lsb(b); b &= b - 1; return s; }
[[nodiscard]] inline constexpr int popcount(Bitboard b) { return std::popcount(b); }

// NOT std::has_single_bit: that is false for an empty board, where this must
// also be false. `b & (b - 1)` is correct for 0 and one-bit boards alike.
[[nodiscard]] inline constexpr bool more_than_one(Bitboard b) { return b & (b - 1); }

[[nodiscard]] inline constexpr Bitboard sq_bb(Square s) {
    assert(s >= A1 && s <= H8 && "sq_bb() out of range (SQ_NONE?)");
    return 1ULL << s;
}
[[nodiscard]] inline constexpr Bitboard sq_bb(int s) {
    assert(s >= 0 && s < SQUARE_NB && "sq_bb() out of range");
    return 1ULL << s;
}

// ---- Precomputed tables ----------------------------------------------------
extern Bitboard BB_SQUARES[SQUARE_NB];
extern Bitboard BB_FILES[FILE_NB];
extern Bitboard BB_RANKS[RANK_NB];
extern Bitboard BB_ADJACENT_FILES[FILE_NB];
extern Bitboard BB_FORWARD_RANKS[NCOLORS][RANK_NB];
extern Bitboard BB_PASSED_PAWN_MASK[NCOLORS][SQUARE_NB];
extern Bitboard BB_BETWEEN[SQUARE_NB][SQUARE_NB];
extern Bitboard BB_LINE[SQUARE_NB][SQUARE_NB];
extern int      KING_DIST[SQUARE_NB][SQUARE_NB];

// ---- Directional shift (compile-time direction, no wrap) -------------------
template<Direction D>
constexpr Bitboard shift(Bitboard b) {
    constexpr Bitboard notA = ~0x0101010101010101ULL;
    constexpr Bitboard notH = ~0x8080808080808080ULL;
    if constexpr (D == NORTH)      return b << 8;
    if constexpr (D == SOUTH)      return b >> 8;
    if constexpr (D == EAST)       return (b & notH) << 1;
    if constexpr (D == WEST)       return (b & notA) >> 1;
    if constexpr (D == NORTH_EAST) return (b & notH) << 9;
    if constexpr (D == NORTH_WEST) return (b & notA) << 7;
    if constexpr (D == SOUTH_EAST) return (b & notH) >> 7;
    if constexpr (D == SOUTH_WEST) return (b & notA) >> 9;
    return b;
}

// Call once at startup
void init_bitboards();
