#include "attacks.h"

#include <cassert>
#include <cstdint>
#include <cstdlib>

#if !defined(USE_PEXT)
#  include "magics.h"
#  include <algorithm>
#  include <vector>
#endif

alignas(64) SliderSquare Sliders[SQUARE_NB];

namespace {

// One entry per subset of each square's mask.
constexpr int BISHOP_ENTRIES = 5248;
constexpr int ROOK_ENTRIES   = 102400;
alignas(64) Bitboard BishopTable[BISHOP_ENTRIES];
alignas(64) Bitboard RookTable[ROOK_ENTRIES];

// The attacks from `s` along `steps`, each line up to and including its first
// blocker.
Bitboard walk(int s, const int (&steps)[4][2], Bitboard occ) {
    Bitboard attacks = 0;
    for (const auto& [dr, df] : steps)
        for (int r = (s >> 3) + dr, f = (s & 7) + df; r >= 0 && r < 8 && f >= 0 && f < 8; r += dr, f += df) {
            const Bitboard square = Bitboard(1) << (r * 8 + f);
            attacks |= square;
            if (occ & square)
                break;
        }
    return attacks;
}

// The squares of the lines whose occupancy can shorten them: a line's last
// square never does.
Bitboard relevant_mask(int s, const int (&steps)[4][2]) {
    Bitboard mask = 0;
    for (const auto& [dr, df] : steps)
        for (int r = (s >> 3) + dr, f = (s & 7) + df;
             r + dr >= 0 && r + dr < 8 && f + df >= 0 && f + df < 8; r += dr, f += df)
            mask |= Bitboard(1) << (r * 8 + f);
    return mask;
}

// Calls fn for every subset of `mask`, the empty one first.
template<class Fn>
void for_each_subset(Bitboard mask, Fn&& fn) {
    Bitboard occ = 0;
    do {
        fn(occ);
        occ = (occ - mask) & mask;
    } while (occ);
}

#if !defined(USE_PEXT)
// Fills `table` through `magic`; false when two attack sets meet in one slot.
bool fill_by_magic(int s, const int (&steps)[4][2], Bitboard mask, std::uint64_t magic, int shift,
                   Bitboard* table) {
    if (!magic)
        return false;
    std::fill(table, table + (std::size_t(1) << (64 - shift)), Bitboard(0));
    bool ok = true;
    for_each_subset(mask, [&](Bitboard occ) {
        const Bitboard attacks = walk(s, steps, occ);
        Bitboard& slot = table[(occ * magic) >> shift];
        if (slot && slot != attacks)
            ok = false;
        slot = attacks;
    });
    return ok;
}

std::uint64_t next_random(std::uint64_t& state) {
    std::uint64_t z = (state += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}
#endif

// One line pair of one square; returns the slots it took.
int init_line(SliderSquare::Line& line, int s, const int (&steps)[4][2], Bitboard* table,
              [[maybe_unused]] std::uint64_t baked) {
    const int bits = popcount(relevant_mask(s, steps));
    line.mask  = relevant_mask(s, steps);
    line.table = table;
#if defined(USE_PEXT)
    for_each_subset(line.mask, [&](Bitboard occ) { table[_pext_u64(occ, line.mask)] = walk(s, steps, occ); });
#else
    line.shift = 64 - bits;
    line.magic = baked;
    if (!fill_by_magic(s, steps, line.mask, baked, line.shift, table)) {
        // A stale constant costs start-up time, never correctness.
        ++g_baked_magic_fallbacks;
        std::uint64_t state = 1234567890123ULL + std::uint64_t(s);
        do
            line.magic = next_random(state) & next_random(state) & next_random(state);
        while (!fill_by_magic(s, steps, line.mask, line.magic, line.shift, table));
    }
#endif
    return 1 << bits;
}

} // namespace

#if !defined(USE_PEXT)
int g_baked_magic_fallbacks = 0;
#endif

void init_attacks() {
#if !defined(USE_PEXT)
    g_baked_magic_fallbacks = 0;
    const std::uint64_t* const bishop_magics = BAKED_BISHOP_MAGICS;
    const std::uint64_t* const rook_magics   = BAKED_ROOK_MAGICS;
#else
    constexpr std::uint64_t none[SQUARE_NB] = {};
    const std::uint64_t* const bishop_magics = none;
    const std::uint64_t* const rook_magics   = none;
#endif
    int bishop = 0, rook = 0;
    for (int s = 0; s < SQUARE_NB; ++s) {
        bishop += init_line(Sliders[s].bishop, s, attack_tables::BISHOP_STEPS, BishopTable + bishop, bishop_magics[s]);
        rook   += init_line(Sliders[s].rook, s, attack_tables::ROOK_STEPS, RookTable + rook, rook_magics[s]);
    }
    assert(bishop == BISHOP_ENTRIES && rook == ROOK_ENTRIES);
}
