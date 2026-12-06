#pragma once

// The rebuilt evaluation's start: material and the piece-square tables, the
// material imbalance with its cache, and the game phase.
// Part of the evaluator's single translation unit: included by src/eval.cpp
// alone. Include it nowhere else.

#include "eval_rb_common.h"

// Material plus piece-square value by piece and square is PIECE_SQUARE
// (psq_table.h), baked from g_eval_params by init_eval_tables(); the board
// keeps each position's sums of it.

namespace rb {

// The phase from both sides' non-pawn material: PHASE_MIDGAME at or above
// the midgame limit, 0 at or below the endgame limit, linear and truncated
// between.
inline int game_phase(const Board& b) {
    const int npm = std::clamp(non_pawn_material(b), EVS(endgame_limit), EVS(midgame_limit));
    return (npm - EVS(endgame_limit)) * PHASE_MIDGAME / (EVS(midgame_limit) - EVS(endgame_limit));
}

// One side's second-degree imbalance polynomial. `ours` and `theirs` are the
// piece counts: the bishop pair, then pawns, knights, bishops, rooks, queens.
inline int imbalance_polynomial(const int ours[6], const int theirs[6], const EvalParams& p) {
    int bonus = 0;
    for (int i = 0; i < 6; i++) {
        if (!ours[i])
            continue;
        int v = p.imb_ours[i * (i + 1) / 2 + i] * ours[i];
        for (int j = 0; j < i; j++)
            v += p.imb_ours[i * (i + 1) / 2 + j] * ours[j]
               + p.imb_theirs[i * (i - 1) / 2 + j] * theirs[j];
        bonus += ours[i] * v;
    }
    return bonus;
}

// The entry for b's material: the imbalance, added to both halves, and what
// else the evaluation reads from the ten piece counts (ImbalanceEntry). All
// are functions of the counts and the parameters alone, so the caller's table
// caches them under those counts and the parameters' generation.
inline const ImbalanceEntry& material_entry(const Board& b,
                                            ImbalanceEntry (&table)[1 << IMBALANCE_TABLE_BITS],
                                            int& generation, int tables_generation) {
    int counts[NCOLORS][6];
    for (int c = 0; c < NCOLORS; c++) {
        counts[c][0] = count(b, Color(c), BISHOP) > 1;
        counts[c][1] = count(b, Color(c), PAWN);
        counts[c][2] = count(b, Color(c), KNIGHT);
        counts[c][3] = count(b, Color(c), BISHOP);
        counts[c][4] = count(b, Color(c), ROOK);
        counts[c][5] = count(b, Color(c), QUEEN);
    }
    if (generation != tables_generation) {
        std::memset(table, 0, sizeof(table));
        generation = tables_generation;
    }
    uint64_t key = 1;  // 0 is an empty slot
    for (int c = 0; c < NCOLORS; c++)
        for (int i = 1; i < 6; i++)
            key = key << 6 | static_cast<uint64_t>(counts[c][i]);
    ImbalanceEntry& entry = table[(key * 0x9E3779B97F4A7C15ull) >> (64 - IMBALANCE_TABLE_BITS)];
    if (entry.key != key) {
        entry.key = key;
        const EvalParams& p = g_eval_params;
        entry.value = (imbalance_polynomial(counts[WHITE], counts[BLACK], p)
                     - imbalance_polynomial(counts[BLACK], counts[WHITE], p)) / 16;
        // counts[c]: the bishop pair, pawns, knights, bishops, rooks, queens.
        int npm[NCOLORS], phase24 = 0;
        for (int c = 0; c < NCOLORS; c++) {
            npm[c] = counts[c][2] * NPM_KNIGHT + counts[c][3] * NPM_BISHOP
                   + counts[c][4] * NPM_ROOK + counts[c][5] * NPM_QUEEN;
            phase24 += counts[c][2] * PHASE_W[KNIGHT] + counts[c][3] * PHASE_W[BISHOP]
                     + counts[c][4] * PHASE_W[ROOK] + counts[c][5] * PHASE_W[QUEEN];
            entry.pawns[c] = int8_t(counts[c][1]);
        }
        entry.npm = npm[WHITE] + npm[BLACK];
        const int clamped = std::clamp(entry.npm, EVS(endgame_limit), EVS(midgame_limit));
        entry.phase = int16_t((clamped - EVS(endgame_limit)) * PHASE_MIDGAME
                              / (EVS(midgame_limit) - EVS(endgame_limit)));
        entry.piece_phase = int8_t(std::min(phase24, TOTAL_PHASE));
        if (counts[WHITE][5] + counts[BLACK][5] == 1) {
            const int minors = counts[WHITE][5] == 1 ? BLACK : WHITE;
            // In eighths (the form's 37 and 3 were 296 and 24). At the range ends and
            // ten minors it is 124, inside the int8_t.
            entry.queen_sf = int8_t((EVS(sf_queen_base)
                                     + EVS(sf_queen_minor) * (counts[minors][3] + counts[minors][2])) / 8);
        } else {
            entry.queen_sf = -1;
        }
        entry.one_bishop_each = counts[WHITE][3] == 1 && counts[BLACK][3] == 1;
        entry.bishop_each_only = npm[WHITE] == NPM_BISHOP && npm[BLACK] == NPM_BISHOP;
        entry.rook_each_only = npm[WHITE] == NPM_ROOK && npm[BLACK] == NPM_ROOK;
        entry.layer_silent = counts[WHITE][1] && counts[BLACK][1]
                          && counts[WHITE][2] + counts[WHITE][3] + counts[WHITE][5]
                           + counts[BLACK][2] + counts[BLACK][3] + counts[BLACK][5] > 0;
    }
    RB_REST(IMBALANCE, entry.value, entry.value);
    return entry;
}

// Material and the tables: the board's kept sums when they were built on the
// current tables, else the walk over every piece. A trace build always walks,
// since the tuner needs each piece's coefficients.
inline Score material(const Board& b, int tables_generation) {
#ifndef TEXEL_TRACE
    if (b.psq_generation() == tables_generation) {
        const PieceSquareValue v = b.psq_sums();
        return {v.mg, v.eg};
    }
#else
    (void)tables_generation;
#endif
    Score s;
    for (Bitboard bb = b.all_pieces(); bb; ) {
        const int sq = pop_lsb(bb);
        const PieceSquareValue& v = PIECE_SQUARE[b.piece_on(Square(sq))][sq];
        s.mg += v.mg;
        s.eg += v.eg;
#ifdef TEXEL_TRACE
        const Piece pc = b.piece_on(Square(sq));
        const int sign = color_of(pc) == WHITE ? 1 : -1;
        const int pt = type_of(pc);
        const int pst_sq = color_of(pc) == WHITE ? sq : (sq ^ 56);
        TR_MG(MgVal, pt, sign);
        TR_EG(EgVal, pt, sign);
        TR_PST_MG(pt, pst_sq, sign);
        TR_PST_EG(pt, pst_sq, sign);
#endif
    }
    return s;
}

} // namespace rb
