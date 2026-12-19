#pragma once

// The history tables, one set per search thread. Each is a type that owns its
// storage, its saturation bound and its ageing, so that it can be tested
// without a search; search_history_core.cpp decides what trains them.
// The capture, continuation and pawn tables key a move by its coloured piece:
// a row keyed by type alone would serve one colour the other's training.

#include "kernel_literals.h"
#include "large_pages.h"
#include "types.h"

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <memory>

#ifdef BASILISK_DIAGNOSTIC
#include "history_shadow.h"
#define HIST_SHADOW(statement) (statement)
#else
#define HIST_SHADOW(statement) ((void)0)
#endif

// The piece index of the piece-keyed tables: colour * 7 + type, so
// NO_PIECE_TYPE of either colour is 0 or 7.
inline constexpr int HIST_PIECE_NB = int(NCOLORS) * int(PIECE_TYPE_NB);
inline constexpr int hist_piece(Color c, PieceType pt) {
    return int(c) * PIECE_TYPE_NB + int(pt);
}
inline constexpr int hist_piece(Piece p) { return hist_piece(color_of(p), type_of(p)); }

// History gravity: a clamped bonus pulls the entry toward the bound of its
// sign by its share of the remaining distance, so repeated bonuses saturate
// and never overflow. LIMIT is the bound's compiled value, which the width
// proofs read.
template<int KernelLiterals::*Bound>
struct HistoryBound {
    static constexpr int LIMIT = kKernelLiteralDefaults.*Bound;
    static_assert(LIMIT > 0 && LIMIT <= 32767, "an entry is a signed 16-bit value");
    static void update(int16_t& e, int bonus) {
#ifdef BASILISK_LITERAL_SCREEN
        const int limit = std::min(g_kernel_literals.*Bound, 32767);
#else
        constexpr int limit = LIMIT;
#endif
        const int b = std::clamp(bonus, -limit, limit);
        e = static_cast<int16_t>(e + b - e * std::abs(b) / limit);
    }
};

// Whole-table helpers over nested int16 arrays.
inline void fill_entries(int16_t& e, int value) { e = static_cast<int16_t>(value); }
template<class T, size_t N>
void fill_entries(T (&a)[N], int value) { for (auto& x : a) fill_entries(x, value); }

inline void scale_entries(int16_t& e, int num, int den) { e = static_cast<int16_t>(e * num / den); }
template<class T, size_t N>
void scale_entries(T (&a)[N], int num, int den) { for (auto& x : a) scale_entries(x, num, den); }

// Quiet moves by colour and from-to (the butterfly table).
struct MainHistory : HistoryBound<&KernelLiterals::bound_main> {
    int16_t entry[NCOLORS][SQUARE_NB][SQUARE_NB];
};

// Captures by attacking piece, destination and captured piece type (the
// victim's colour is the attacker's opposite).
struct CaptureHistory : HistoryBound<&KernelLiterals::bound_capture> {
    int16_t entry[HIST_PIECE_NB][SQUARE_NB][PIECE_TYPE_NB];
};

// A [piece][to] row: one continuation-history leaf, selected by an earlier
// move and read for the move being scored.
struct PieceToHistory : HistoryBound<&KernelLiterals::bound_cont> {
    int16_t entry[HIST_PIECE_NB][SQUARE_NB];
};

// Continuation history: the row an earlier move selects, by whether it was
// made in check, whether it was a capture, its piece and its destination.
// Records without a move point to the sentinel row, which no update reaches.
struct ContinuationHistory {
    PieceToHistory row[2][2][HIST_PIECE_NB][SQUARE_NB];
};

// Quiet moves by pawn structure: a bucket per pawn-key hash, each a
// [piece][to] row.
struct PawnHistoryBucket : HistoryBound<&KernelLiterals::bound_pawn> {
    int16_t entry[HIST_PIECE_NB][SQUARE_NB];
};
struct PawnHistory {
    static constexpr int MAX_BUCKETS_LOG2 = 13;
    static constexpr int MAX_BUCKETS = 1 << MAX_BUCKETS_LOG2;
    PawnHistoryBucket bucket[MAX_BUCKETS];
};

// Quiet moves at the first plies of the search, by ply and from-to.
struct LowPlyHistory : HistoryBound<&KernelLiterals::bound_low_ply> {
    static constexpr int PLIES = 5;
    int16_t entry[PLIES][SQUARE_NB][SQUARE_NB];
};

// How often the TT move turned out best.
struct TTMoveHistory : HistoryBound<&KernelLiterals::bound_tt_move> {
    int16_t value;
};

// A quiet move's history score: its main and two nearest continuation entries,
// in 1/1024. A capture's is its captured value plus its capture history. `of`
// is the compiled weights, for the width proofs.
struct QuietStatScore {
    static constexpr int MAIN = kKernelLiteralDefaults.stat_main;
    static constexpr int CONT1 = kKernelLiteralDefaults.stat_cont1;
    static constexpr int CONT2 = kKernelLiteralDefaults.stat_cont2;
    static constexpr int of(int main, int cont1, int cont2) {
        return (MAIN * main + CONT1 * cont1 + CONT2 * cont2) / 1024;
    }
    static int score(int main, int cont1, int cont2) {
        return (KLIT(stat_main) * main + KLIT(stat_cont1) * cont1 + KLIT(stat_cont2) * cont2) / 1024;
    }
};

// Correction histories: the error of the static evaluation against the
// search, by structure and by move pair, in evaluation units.
using CorrectionBound = HistoryBound<&KernelLiterals::bound_corr>;

// A [piece type][to] correction row, selected by an earlier move.
struct PieceToCorrection : HistoryBound<&KernelLiterals::bound_cont_corr> {
    int16_t entry[PIECE_TYPE_NB][SQUARE_NB];
};

// Continuation correction: the row a move selects, by its piece and
// destination. Rows are read only two and four plies on, by the side that made
// the move, so the leaf needs no colour.
struct ContinuationCorrection {
    PieceToCorrection row[HIST_PIECE_NB][SQUARE_NB];
};

// The storage owner: every table one search thread trains, and their
// lifecycle. The three large tables are on large pages where the LargePages
// option and the system allow, so a Searcher stays cheap to construct.
struct CoreHistoryTables {
    // Correction histories keyed by pawn, minor-piece and per-colour
    // non-pawn structure, by side to move; the continuation correction is
    // keyed by move pairs.
    static constexpr int CORR_SIZE = 16384;
    static_assert((CORR_SIZE & (CORR_SIZE - 1)) == 0, "indexed with & (CORR_SIZE - 1)");

    MainHistory    main;
    CaptureHistory capture;
    LowPlyHistory  low_ply;
    TTMoveHistory  tt_move;
    LargePagePtr<ContinuationHistory>    continuation;
    LargePagePtr<PawnHistory>            pawn;
    LargePagePtr<ContinuationCorrection> cont_corr;

    int16_t pawn_corr[NCOLORS][CORR_SIZE];
    int16_t minor_corr[NCOLORS][CORR_SIZE];
    int16_t nonpawn_corr[NCOLORS][NCOLORS][CORR_SIZE];

    CoreHistoryTables();

    // Every entry to zero (ucinewgame).
    void clear();
    // Ageing between searches: the main history keeps main_num/1024 of each
    // entry and the low-ply history restarts at LOW_PLY_REFILL.
    void age(int main_num);
    static constexpr int LOW_PLY_REFILL = kKernelLiteralDefaults.low_ply_refill;

    [[nodiscard]] PieceToHistory* sentinel_row() {
        return &continuation->row[0][0][NO_PIECE_TYPE][0];
    }
    [[nodiscard]] PieceToCorrection* sentinel_corr_row() {
        return &cont_corr->row[NO_PIECE_TYPE][0];
    }

#ifdef BASILISK_DIAGNOSTIC
    // Diagnostic builds: which colour trained each entry of the colourless
    // tables (history_shadow.h).
    std::unique_ptr<CrossColourShadow> shadow;
    static constexpr size_t ROW_CELLS = size_t{HIST_PIECE_NB} * SQUARE_NB;
    static constexpr size_t CORR_ROW_CELLS = size_t{PIECE_TYPE_NB} * SQUARE_NB;
    [[nodiscard]] static size_t capture_cell(int attacker, Square to, PieceType captured) {
        return (static_cast<size_t>(attacker) * SQUARE_NB + static_cast<size_t>(to)) * PIECE_TYPE_NB
               + static_cast<size_t>(captured);
    }
    [[nodiscard]] size_t continuation_cell(const PieceToHistory* row, int piece, Square to) const {
        return row_index(row, &continuation->row[0][0][0][0]) * ROW_CELLS
               + static_cast<size_t>(piece) * SQUARE_NB + static_cast<size_t>(to);
    }
    [[nodiscard]] size_t pawn_cell(const PawnHistoryBucket* bucket, int piece, Square to) const {
        return row_index(bucket, &pawn->bucket[0]) * ROW_CELLS
               + static_cast<size_t>(piece) * SQUARE_NB + static_cast<size_t>(to);
    }
    [[nodiscard]] size_t cont_corr_cell(const PieceToCorrection* row, PieceType pt, Square to) const {
        return row_index(row, &cont_corr->row[0][0]) * CORR_ROW_CELLS
               + static_cast<size_t>(pt) * SQUARE_NB + static_cast<size_t>(to);
    }

private:
    // The row's position in its table, from its address: rows are stored
    // contiguously in each table's nested array.
    template<class Row>
    [[nodiscard]] static size_t row_index(const Row* row, const Row* first) {
        return static_cast<size_t>(reinterpret_cast<const char*>(row)
                                   - reinterpret_cast<const char*>(first)) / sizeof(Row);
    }
#endif
};
