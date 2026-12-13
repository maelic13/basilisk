#pragma once

// The attack tables. Leapers and empty-board rays are constants; the sliders
// look their attacks up by the occupancy of their lines, through PEXT where
// the build has it and through magics elsewhere. Everything a lookup needs of
// one square, for the bishop and the rook, sits in one cache line.

#include "bitboard.h"
#include "types.h"

#include <cstdint>

#if defined(USE_PEXT)
#  include <immintrin.h>
#endif

namespace attack_tables {

struct BySquare {
    Bitboard of[SQUARE_NB] = {};
    constexpr Bitboard operator[](int s) const { return of[s]; }
};
struct ByColorAndSquare {
    BySquare of[NCOLORS];
    constexpr const BySquare& operator[](int c) const { return of[c]; }
};

// Every square reached from `s` by `steps`, each repeated to the edge when
// `slides`.
template<std::size_t N>
consteval BySquare reach(const int (&steps)[N][2], bool slides) {
    BySquare table{};
    for (int s = 0; s < SQUARE_NB; ++s)
        for (const auto& [dr, df] : steps)
            for (int r = (s >> 3) + dr, f = (s & 7) + df; r >= 0 && r < 8 && f >= 0 && f < 8;
                 r += dr, f += df) {
                table.of[s] |= Bitboard(1) << (r * 8 + f);
                if (!slides)
                    break;
            }
    return table;
}

inline constexpr int KNIGHT_STEPS[8][2] = {{2, 1}, {2, -1}, {1, 2}, {1, -2}, {-1, 2}, {-1, -2}, {-2, 1}, {-2, -1}};
inline constexpr int KING_STEPS[8][2]   = {{1, 0}, {1, 1}, {0, 1}, {-1, 1}, {-1, 0}, {-1, -1}, {0, -1}, {1, -1}};
inline constexpr int BISHOP_STEPS[4][2] = {{1, 1}, {1, -1}, {-1, 1}, {-1, -1}};
inline constexpr int ROOK_STEPS[4][2]   = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
inline constexpr int WHITE_PAWN_STEPS[2][2] = {{1, 1}, {1, -1}};
inline constexpr int BLACK_PAWN_STEPS[2][2] = {{-1, 1}, {-1, -1}};
inline constexpr int DIAGONAL_STEPS[2][2]     = {{1, 1}, {-1, -1}};
inline constexpr int ANTIDIAGONAL_STEPS[2][2] = {{1, -1}, {-1, 1}};

} // namespace attack_tables

alignas(64) inline constexpr auto KnightAttacks = attack_tables::reach(attack_tables::KNIGHT_STEPS, false);
alignas(64) inline constexpr auto KingAttacks   = attack_tables::reach(attack_tables::KING_STEPS, false);
// PawnAttacks[c][s]: the squares a pawn of c on s attacks.
alignas(64) inline constexpr attack_tables::ByColorAndSquare PawnAttacks = {
    {attack_tables::reach(attack_tables::WHITE_PAWN_STEPS, false),
     attack_tables::reach(attack_tables::BLACK_PAWN_STEPS, false)}};

// The lines of a slider on an empty board, its own square excluded.
alignas(64) inline constexpr auto BishopRays = attack_tables::reach(attack_tables::BISHOP_STEPS, true);
alignas(64) inline constexpr auto RookRays   = attack_tables::reach(attack_tables::ROOK_STEPS, true);
alignas(64) inline constexpr auto QueenRays  = attack_tables::reach(attack_tables::KING_STEPS, true);
alignas(64) inline constexpr auto DiagonalRays     = attack_tables::reach(attack_tables::DIAGONAL_STEPS, true);
alignas(64) inline constexpr auto AntidiagonalRays = attack_tables::reach(attack_tables::ANTIDIAGONAL_STEPS, true);

// ---- Sliders through an occupancy ----------------------------------------------

struct SliderSquare {
    struct Line {
        Bitboard        mask = 0;         // the squares whose occupancy matters
        const Bitboard* table = nullptr;  // this square's attack sets
#if !defined(USE_PEXT)
        std::uint64_t   magic = 0;
        int             shift = 0;
#endif
        [[nodiscard]] Bitboard attacks(Bitboard occ) const {
#if defined(USE_PEXT)
            return table[_pext_u64(occ, mask)];
#else
            return table[((occ & mask) * magic) >> shift];
#endif
        }
    };
    Line bishop, rook;
};
static_assert(sizeof(SliderSquare) <= 64, "a square's two lookups share a cache line");
extern SliderSquare Sliders[SQUARE_NB];

[[nodiscard]] inline Bitboard bishop_attacks(Square s, Bitboard occ) { return Sliders[s].bishop.attacks(occ); }
[[nodiscard]] inline Bitboard rook_attacks(Square s, Bitboard occ)   { return Sliders[s].rook.attacks(occ); }
[[nodiscard]] inline Bitboard queen_attacks(Square s, Bitboard occ) {
    return bishop_attacks(s, occ) | rook_attacks(s, occ);
}

// Fills the slider tables. Once at start-up.
void init_attacks();

#if !defined(USE_PEXT)
// Squares whose baked magic failed its check during the last init_attacks()
// and took a searched one instead: 0 in a healthy build.
extern int g_baked_magic_fallbacks;
#endif
