#pragma once

// The staged move picker:
// 1. the TT move, when it is legal;
// 2. good captures (captures and queen promotions), by capture history plus
// seven times the captured value, each delivered if its SEE clears a share of
// its score and set aside otherwise;
// 3. good quiets, by the histories, checks and threats;
// 4. the captures set aside;
// 5. the remaining quiets.
// skip_quiets() ends quiet delivery. In check the same stages deliver the
// legal evasions.
// All moves of a node live in the caller's 256-slot buffer: [0,
// end_bad_captures) set aside, [end_bad_captures, end_captures) being scanned,
// [end_captures, end_quiets) the quiets.

#include "board.h"
#include "history_core.h"
#include "search_root.h"
#include "search_types.h"
#include "threats.h"

#include <utility>

// A piece's value in history units, added to a sum of histories (a capture's
// victim, a threatened piece). SEE, futility and the evaluation use
// PIECE_VALUE.
inline constexpr int HIST_PIECE_VALUE[PIECE_TYPE_NB] = {0, 208, 781, 825, 1276, 2538, 0};

// Whether a move belongs to the capture stage: it takes a piece (en passant
// included) or promotes to a queen. Castling is quiet.
inline bool is_capture_stage(const Board& board, Move m) {
    return board.piece_on(to_sq(m)) != NO_PIECE || move_type(m) == EN_PASSANT
        || (move_type(m) == PROMOTION && promo_type(m) == QUEEN);
}

// A move that takes a piece, en passant included; a promotion that takes
// nothing does not. Correction training and ProbCut read this one.
inline bool captures_piece(const Board& board, Move m) {
    return board.piece_on(to_sq(m)) != NO_PIECE || move_type(m) == EN_PASSANT;
}

// The test a table move passes before it is played: a legal move of the side
// to move. A key collision can hand the node any 16 bits.
inline bool table_move_usable(const Board& board, Move m) {
    if (m == MOVE_NONE)
        return false;
    const Piece p = board.piece_on(from_sq(m));
    return p != NO_PIECE && color_of(p) == board.turn() && board.is_legal(m);
}

class CoreMovePicker {
public:
    // The stage that produced the move next() just returned.
    enum class Src { None, TT, GoodTactical, Quiet, BadTactical };

    // `cont[k]` is the continuation row selected by the move k + 1 plies
    // back. `root` is the root's ordering inputs, null below the root.
    CoreMovePicker(const Board& board, const CoreHistoryTables& history,
                   const PawnHistoryBucket& pawn, const PieceToHistory* const cont[6],
                   Move tt_move, Move excluded, int depth, int ply,
                   const RootOrdering* root, ScoredMove* buffer)
        : board_(board), history_(history), pawn_(pawn), cont_(cont),
          tt_move_(tt_move), excluded_(excluded), depth_(depth), ply_(ply),
          root_(root), moves_(buffer) {}

    Move next();
    void skip_quiets() { skip_quiets_ = true; }
    [[nodiscard]] bool quiets_skipped() const { return skip_quiets_; }
    [[nodiscard]] Src last_source() const { return last_src_; }
#if defined(BASILISK_TUNE) || defined(BASILISK_DIAGNOSTIC)
    // The first quiet skip_quiets() keeps from being delivered, in the order
    // it would have come, or MOVE_NONE. Quiets not yet generated are
    // generated and ordered into `scratch`; delivery is unchanged.
    Move first_denied_quiet(ScoredMove* scratch);
#endif

    // The compiled threshold; the picker reads the kernel literal behind it.
    static constexpr int GOOD_QUIET_THRESHOLD = kKernelLiteralDefaults.pick_good_quiet;

private:
    enum class Stage { TT, CaptureInit, GoodCapture, QuietInit, GoodQuiet, BadCapture, BadQuiet, Done };

    int  score_captures(const MoveList& list, int at);
    int  score_quiets(const MoveList& list, int at, const Threats& threats);
    int  root_ordering(Move m) const;
    void add_root_ordering(int begin, int end);

    const Board& board_;
    const CoreHistoryTables& history_;
    const PawnHistoryBucket& pawn_;
    const PieceToHistory* const* cont_;
    Move tt_move_;
    Move excluded_;
    int depth_;
    int ply_;
    const RootOrdering* root_;
    ScoredMove* moves_;

    Stage stage_ = Stage::TT;
    bool tt_delivered_ = false;
    bool skip_quiets_ = false;
    int cur_ = 0;
    int end_bad_captures_ = 0;
    int end_captures_ = 0;
    int end_quiets_ = 0;
    Src last_src_ = Src::None;
};

// A capture-stage move's ordering score: its capture history plus seven
// times the captured value (in history units).
int capture_order_score(const Board& board, const CoreHistoryTables& history, Move m);

// ProbCut's candidates: the TT move when it is a capture or queen promotion,
// then the capture stage in order, each only if its SEE clears `threshold`;
// never the excluded move or an underpromotion.
class ProbCutPicker {
public:
    ProbCutPicker(const Board& board, const CoreHistoryTables& history, Move tt_move,
                  Move excluded, int threshold, ScoredMove* buffer)
        : board_(board), history_(history), tt_move_(tt_move), excluded_(excluded),
          threshold_(threshold), moves_(buffer) {}

    Move next();

private:
    enum class Stage { TT, Init, Captures, Done };
    // A capture or a queen promotion: what this picker delivers.
    bool candidate(Move m) const;

    const Board& board_;
    const CoreHistoryTables& history_;
    Move tt_move_;
    Move excluded_;
    int threshold_;
    ScoredMove* moves_;
    Stage stage_ = Stage::TT;
    bool tt_delivered_ = false;
    int cur_ = 0;
    int end_ = 0;
};

// Sorts [begin, end) in descending score order up to and including `limit`;
// the order of the moves below it is left unspecified.
void partial_insertion_sort(ScoredMove* begin, ScoredMove* end, int limit);

// Selects the best-scored move of [idx, n) into slot idx and returns it, ties
// to the first (quiescence's capture loop).
inline Move pick_next(ScoredMove* moves, int idx, int n) {
    ScoredMove* const first = moves + idx;
    ScoredMove* best = first;
    int best_score = first->score;
    for (ScoredMove* it = first + 1, *end = moves + n; it != end; ++it)
        if (it->score > best_score) {
            best = it;
            best_score = it->score;
        }
    if (best != first)
        std::swap(*first, *best);
    return first->move;
}
