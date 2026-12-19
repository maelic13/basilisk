#pragma once

#include <cstdint>
#include <memory>
#include <string>

#include "board.h"
#include "constants.h"
#include "eval_params.h"
#include "eval_structure.h"

// A pawn structure's entry: each side's score and what the later families read
// from it, and each king's pawn shelter, valid while the king square and
// castling rights stay those stored.
struct PawnEntry {
    Key      key;
    int      score[NCOLORS][2];
    Bitboard passed[NCOLORS];
    Bitboard attacks[NCOLORS];
    Bitboard attacks_span[NCOLORS];   // every square our pawns may still attack
    int      blocked_count;
    Square   king_square[NCOLORS];
    int      castling[NCOLORS];
    int      king_safety[NCOLORS][2];
};

static constexpr int PAWN_TABLE_SIZE = 16384;

// The material imbalance and the rest that depends on the ten piece counts
// alone, cached under those counts, six bits each, so an entry can never
// answer for other material.
struct ImbalanceEntry {
    uint64_t key;
    int      value;            // the imbalance, added to both halves
    int      npm;              // both sides' non-pawn material
    int16_t  phase;            // the taper's phase, 0 to PHASE_MIDGAME
    int8_t   piece_phase;      // the piece-count phase, 0 to TOTAL_PHASE
    int8_t   pawns[NCOLORS];   // each side's pawns
    int8_t   queen_sf;         // the general factor with one queen on the board, else -1
    bool     one_bishop_each;  // each side has one bishop: opposite bishops are possible
    bool     bishop_each_only; // each side's non-pawn material is one bishop
    bool     rook_each_only;   // each side's non-pawn material is one rook
    // Both sides have a pawn and a knight, bishop or queen is on the board, so
    // no rule of the endgame layer can fire and the mate drive is 0.
    bool     layer_silent;
};

static constexpr int IMBALANCE_TABLE_BITS = 10;

// The one conversion from the evaluation's units to centipawns: v * S / 1024,
// truncated. A gauge, not a fitted value.
inline constexpr int EVAL_REBUILD_CONVERSION_S = 620;

// One position's intermediate values, in the families' units and White's view.
// Pairs are {middlegame, endgame}; families in EvalFamily's order; piece types
// knights, bishops, rooks, queens.
struct EvalRebuildRecord {
    int lazy = 0;
    int psq[2] = {}, imbalance[2] = {};
    int family[7][2] = {};
    int piece_type[4][2] = {};
    int complexity[2] = {}, adjusted[2] = {};
    int ph = 0, strong = 0, general_sf = 64, sf = 64, v = 0;
    // What the endgame layer did (0 silent, 1 scaled, 2 overridden; sf is -1
    // where it acted), whether the mate drive fired, the score the layer read
    // and whether it gave a draw verdict.
    int layer = 0, drove = 0, layer_input = 0, verdict = 0;
};

// The search treats any score at or above MATE_SCORE - MAX_PLY as a mate and
// ply-adjusts it on its way into the TT, so a STATIC evaluation must stay
// strictly below it.
inline constexpr int KBNK_STATIC_MATE_FLOOR = MATE_SCORE - MAX_PLY;

// The pawn cache is indexed `pkey & (PAWN_TABLE_SIZE - 1)`, which is a
// modulo only for powers of two — a non-pow2 size would silently alias entries
// (returning another position's pawn eval) rather than fail.
static_assert((PAWN_TABLE_SIZE & (PAWN_TABLE_SIZE - 1)) == 0,
              "PAWN_TABLE_SIZE must be a power of two: indexed with & (SIZE - 1)");

#ifdef BASILISK_TUNE
// How often the search meets each endgame family (tune builds only).
// `classified` counts every evaluated position of at most seven men; the
// families overlap, so they do not sum to it.
struct EndgameOccurrenceCounters {
    int64_t krpkr = 0, krpkb = 0, kpsk = 0, kpk = 0, krkp = 0;
    int64_t kbpsk = 0, kpkp = 0, kqkp = 0, kbpkb = 0, kbppkb = 0;
    int64_t krkn = 0, krkb = 0, kbpkn = 0, knnkp = 0, knnk = 0;
    int64_t kqkr = 0, kqkrps = 0, krppkrp = 0, kxk = 0, kbnk = 0;
    int64_t classified = 0;

    void reset() noexcept { *this = EndgameOccurrenceCounters{}; }
};
#endif

class Evaluator {
public:
    Evaluator();
    // The evaluation the search serves: evaluate_undamped() with the rule-50
    // damping at the board's halfmove clock.
    int evaluate(const Board& b);
    // Side-to-move evaluation without the halfmove clock, so it is a function
    // of the position key alone. This is the value the TT may store and reuse;
    // the damping is applied at the reading node's own clock.
    int evaluate_undamped(const Board& b);
    // Whether evaluate_undamped(b) is a draw verdict: a 0 that classifies the
    // position and does not estimate it. Evaluates b again; meant for
    // positions whose evaluation is 0.
    bool draw_verdict(const Board& b);
    void clear_pawn_table();
    // Evaluates b and fills `out` with its intermediate values; returns the
    // value evaluate_undamped(b) serves.
    int rebuild_record(const Board& b, EvalRebuildRecord& out);
    // Checks b's material entry field by field against a direct computation,
    // and that a silent endgame layer leaves a spread of scores untouched.
    // Returns nullptr when everything agrees, else the first field that does
    // not.
    const char* material_entry_mismatch(const Board& b);

    // ---- Lazy-exit audit (Tune and Diag builds) ----
    // When diag_lazy is set, a lazy exit also evaluates the whole position on
    // the side and records how far it was off. The score served is the lazy
    // one either way. Sign flips are what the margin promises cannot happen.
    bool    diag_lazy = false;
    int64_t lazy_fires = 0, lazy_sign_flips = 0, lazy_margin_crossings = 0;
    int64_t lazy_absdelta_sum = 0, lazy_absdelta_max = 0;

    // ---- Speed counters (Tune and Diag builds) ----
    // eval_calls / nodes is the share of nodes that pay for a full evaluation;
    // pawn_probes and hits size the pawn cache. Reset per `go`.
    int64_t eval_calls = 0;
    int64_t pawn_probes = 0, pawn_hits = 0;
    // Evaluations past the first lazy exit on a board without a queen, and
    // the passers of both sides there.
    int64_t queenless_evals = 0, passers_seen = 0;
    // Values clamped inside the known-win band. Reset per `go` alongside the
    // counters above.
    int64_t rebuild_clamps = 0;
    // The audit split by the lazy exit taken ([0] the first, [1] the second).
    // A crossing is a full score that would not pass that exit's own test.
    struct LazyExitAudit {
        int64_t fires = 0, sign_flips = 0, crossings = 0;
        int64_t absdelta_sum = 0, absdelta_max = 0;
    };
    LazyExitAudit lazy_exit_audit[2];

#ifdef BASILISK_TUNE
    // Enabled only by the hidden tune-build UCI `Diag` option. Counted at the
    // top of evaluate(), before any endgame or lazy-eval early return, because
    // every invocation represents a family reached by the search tree.
    bool diag_endgames = false;
    EndgameOccurrenceCounters endgame_occurrence;
#endif

private:
    // Its entries hold each king's shelter too, so the table is some 1.8 MB:
    // on the heap, allocated once, so that an evaluator still fits on a
    // thread's stack.
    struct PawnTable {
        PawnEntry entries[PAWN_TABLE_SIZE];
    };
    std::unique_ptr<PawnTable> pawn_table_ = std::make_unique<PawnTable>();
    ImbalanceEntry imbalance_table_[1 << IMBALANCE_TABLE_BITS];
    int imbalance_generation_ = 0;

    int evaluate_full(const Board& b, bool& verdict, bool query);
};

// The opposite-bishop scale eases toward normal as pawns are added and never
// passes it: a draw scaler must not amplify. Shared with the tuner.
inline int ocb_draw_scale(int total_pawns) {
    const int scale = 32 + total_pawns * 4;
    return scale < 48 ? scale : 48;
}

// ---- Draw-scaling formulas shared with the tuner ----
// The tuner must reproduce the evaluator's draw scaling, or it fits a function
// the engine does not compute and nothing fails loudly. Each formula is
// defined once, here.

inline constexpr Bitboard EVAL_DARK_SQUARES = 0xAA55AA55AA55AA55ULL;

// The static "won, mate is technique" magnitude: every known-win class
// scores at or above it. The search reads it too, as the edge below which
// a stand-pat says nothing about what a capture leaves.
inline constexpr int KNOWN_WIN = 10000;

// Bare-king wins against a queen or a rook sit in tiers by the winner's
// strongest piece (apply_endgame), above every minor-piece mate.
inline constexpr int BARE_KING_QUEEN_TIER = 28700;
inline constexpr int BARE_KING_ROOK_TIER  = 26100;

// Rule-50 damping: the evaluation decays toward zero as the halfmove clock
// grows, keeping about half at clock 99. A line to zero would tell the search
// that every long-clock position is already drawn.
inline constexpr int DAMP_RULE50_DEN = 199;
[[nodiscard]] inline int damp_rule50_scale_num(int halfmove_clock) {
    return DAMP_RULE50_DEN - halfmove_clock;
}

// A tier's base is not damped, only the score above it: damped whole it would
// lose more a ply than the king drive gains, and a lower tier could outrank
// it.
[[nodiscard]] inline int damp_rule50(int score, int halfmove_clock) {
    const int magnitude = score < 0 ? -score : score;
    const int base = magnitude >= BARE_KING_QUEEN_TIER ? BARE_KING_QUEEN_TIER
                   : magnitude >= BARE_KING_ROOK_TIER  ? BARE_KING_ROOK_TIER
                                                       : 0;
    const int damped = base + (magnitude - base) * damp_rule50_scale_num(halfmove_clock)
                                                 / DAMP_RULE50_DEN;
    return score < 0 ? -damped : damped;
}

// Division truncates toward zero, so the damping is odd and may be applied to
// a side-to-move score: the result equals damping the white-POV score.
inline int Evaluator::evaluate(const Board& b) {
    const int score = evaluate_undamped(b);
    return b.rule50_count() > 0 ? damp_rule50(score, b.rule50_count()) : score;
}

// The pawnless scale, of 256: `strong`, without pawns and at most a minor
// piece ahead in middlegame values, as a rule cannot force mate. 0 below a
// rook's worth, pawnless_low against at most a bishop's worth, otherwise
// pawnless_high. A discount, not a claim of a draw.
inline constexpr int PAWNLESS_SCALE_NORMAL = 256;
[[nodiscard]] inline int pawnless_scale(const Board& b, Color strong) {
    if (b.piece_bb(strong, PAWN))
        return PAWNLESS_SCALE_NORMAL;
    auto material = [&](Color c) {
        return popcount(b.piece_bb(c, KNIGHT)) * 781 + popcount(b.piece_bb(c, BISHOP)) * 825
             + popcount(b.piece_bb(c, ROOK)) * 1276 + popcount(b.piece_bb(c, QUEEN)) * 2538;
    };
    const int ours = material(strong), theirs = material(~strong);
    if (ours - theirs > 825)
        return PAWNLESS_SCALE_NORMAL;
    return ours < 1276 ? 0 : theirs <= 825 ? EVS(pawnless_low) : EVS(pawnless_high);
}

// Exactly one bishop each, on opposite colours. Says nothing about the rest of
// the material — the scaler deliberately fires with other pieces present;
// narrowing that scope is a deferred refinement.
[[nodiscard]] inline bool is_opposite_coloured_bishops(const Board& b) {
    const bool wb1 = !more_than_one(b.piece_bb(WHITE, BISHOP)) && b.piece_bb(WHITE, BISHOP);
    const bool bb1 = !more_than_one(b.piece_bb(BLACK, BISHOP)) && b.piece_bb(BLACK, BISHOP);
    if (!wb1 || !bb1)
        return false;
    const bool wb_dark = (b.piece_bb(WHITE, BISHOP) & EVAL_DARK_SQUARES) != 0;
    const bool bb_dark = (b.piece_bb(BLACK, BISHOP) & EVAL_DARK_SQUARES) != 0;
    return wb_dark != bb_dark;
}

[[nodiscard]] inline bool is_lone_king(const Board& b, Color c) {
    return b.occupancy_bb(c) == sq_bb(b.king_square(c));
}

// King and exactly n knights, nothing else.
[[nodiscard]] inline bool is_king_and_n_knights(const Board& b, Color c, int n) {
    return !b.piece_bb(c, PAWN) && !b.piece_bb(c, BISHOP) && !b.piece_bb(c, ROOK)
        && !b.piece_bb(c, QUEEN) && popcount(b.piece_bb(c, KNIGHT)) == n;
}

// KNNK is a dead draw: two knights cannot force mate against a bare king.
[[nodiscard]] inline bool is_knnk_draw(const Board& b) {
    return (is_lone_king(b, WHITE) && is_king_and_n_knights(b, BLACK, 2))
        || (is_lone_king(b, BLACK) && is_king_and_n_knights(b, WHITE, 2));
}

// The rook endings' scales before their floor, or -1 where the rule does not
// apply; for KRP-KR also the draw rule that fired (0 for none). For
// diagnostics; the search never calls them.
int krpkr_scale_unfloored(const Board& b, Color strong, int& draw_rule);
int krppkrp_scale_unfloored(const Board& b, Color strong);

// Global evaluation parameters. Change fields then call init_eval_tables() to apply.
extern EvalParams g_eval_params;

void init_eval_tables(const EvalParams& p = g_eval_params);

// The families of the evaluation, in the order a record holds them.
enum EvalFamily : int {
    EVAL_FAMILY_SPACE    = 0,
    EVAL_FAMILY_MOBILITY = 1,
    EVAL_FAMILY_THREATS  = 2,
    EVAL_FAMILY_KING     = 3,  // the danger index, shelter and storm
    EVAL_FAMILY_PAWNS    = 4,  // pawn structure, passers excluded
    EVAL_FAMILY_PASSERS  = 5,
    EVAL_FAMILY_PIECES   = 6,  // the piece terms, bishop pair excluded
    EVAL_FAMILY_NB       = 7,
};

#ifdef BASILISK_TUNE
// Load BASILISK_EVAL_FILE env-var path (if set) into g_eval_params and rebuild tables.
void load_eval_file_if_set();
// Dump g_eval_params to stdout in "name index value" format (one line per element).
void run_dumpeval();
#endif
