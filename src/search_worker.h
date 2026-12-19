#pragma once

// One search thread: the driver (search_worker.cpp: iterative deepening,
// aspiration, time, root and tablebase helpers, output) and the node kernel
// (search_kernel_core.cpp and the history and picker files). The driver enters
// the kernel only through root_search(), kernel_begin_search() and
// kernel_new_game(), and reads SearchState back.
// SearchConfig is fixed for one `go`; SearchShared is borrowed from the engine
// and the pool; SearchState is this worker's for one search. The evaluator,
// the histories and the LMR table persist across searches.

#include "board.h"
#include "eval.h"
#include "root_clock.h"
#include "search_diagnostics.h"
#include "search_pricing.h"
#include "search_root.h"
#include "search_types.h"
#include "syzygy.h"
#include "tt.h"
#include "zobrist.h"
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <memory>
#include <vector>

// Kernel headers: the tables the node kernel owns and the picker it drives.
#include "history_core.h"
#include "move_picker_core.h"

// The kind of negamax node, fixed at compile time: the root (ply 0, always
// PV), a PV node searched with an open window, or a null-window node.
enum class NodeType { Root, PV, NonPV };

// Inside a pricing probe nothing the engine's own search reads is written.
#ifdef BASILISK_PRICING
#define PRICE_PROBING() (state_.price.probing())
#else
#define PRICE_PROBING() false
#endif

// Node checks: the per-ply record's invariants at every node entry, and the
// width bounds of the history updates. Live in the Diag flavour and in builds
// without NDEBUG. A failure aborts with the condition.
#if defined(BASILISK_DIAGNOSTIC) || !defined(NDEBUG)
#define CORE_NODE_CHECK(cond)                                                   \
    do {                                                                        \
        if (!(cond)) {                                                          \
            std::fprintf(stderr, "node check failed: %s (%s:%d)\n", #cond,      \
                         __FILE__, __LINE__);                                   \
            std::abort();                                                       \
        }                                                                       \
    } while (0)
#else
#define CORE_NODE_CHECK(cond) ((void)0)
#endif

struct SearchConfig {
    SearchLimits limits;
    int  thread_id     = 0;
    int  thread_count  = 1;
    bool update_tt_age = true;   // false when the pool ages the table for all threads
    int  root_filter_index = -1; // -1 = search all root moves
    int  root_filter_count = 1;
};

// A pool's per-`go` resources. All null for a single-thread search.
struct PoolResources {
    std::atomic<int64_t>* nodes  = nullptr;
    std::atomic<int64_t>* tbhits = nullptr;
    RootMoveTable* root_table    = nullptr;
};

struct SearchShared {
    TranspositionTable& tt;
    std::atomic_bool&   stop;
    std::atomic_bool*   ponderhit = nullptr;
    InfoCallback        info;    // set on the reporting thread only
    PoolResources       pool;
};

// Stack records below the root. The kernel reads (ss - n) for n up to this
// many plies; those records are sentinels, and the root is stack[STACK_SENTINELS].
// Seven covers the deepest continuation read (six plies back from a child's
// update).
inline constexpr int STACK_SENTINELS = 7;

struct SearchState {
    Board*   board = nullptr;
    int64_t  nodes = 0;
    int64_t  tb_hits = 0;
    int64_t  nodes_limit = 0;  // 0 = unlimited
    // The pool's node total is published in blocks of sharedNodeBatch. The
    // last published total keeps the node limit sane between flushes; a
    // single-thread search has no pool counter.
    int64_t  shared_nodes_flushed = 0;  // local nodes already published
    int64_t  shared_nodes_total = 0;    // pool total as of the last publish
    int      sel_depth = 0;
    bool     stopped = false;
    // No stop is taken before the first iteration completes, so a stopped
    // search answers with a searched move; that iteration takes well under
    // a millisecond.
    bool     first_iteration_done = false;
    bool     pondering = false;
    Color    root_side = WHITE;
    int      root_game_ply = 0;   // the root's game ply, for the clock at ponderhit

    std::chrono::steady_clock::time_point start_time{};
    double soft_limit = 0.0;  // the optimum: each iteration's factors multiply it
    double hard_limit = 0.0;  // absolute maximum

    std::vector<Syzygy::RootMoveInfo> root_tb_moves;
    // The first move of the last line-1 `info` this thread printed, so the
    // search can repeat the result's line when `bestmove` names another move.
    Move last_line_move = MOVE_NONE;
    // In-search tablebase probes: off when the root was ranked by DTZ, or by
    // WDL and not winning.
    bool tb_probe_in_search = true;
    // The root's move-ordering inputs, set at the start of each search.
    RootOrdering root_ordering;
    int multipv_lines = 1;
    int64_t root_depth_nodes = 0;
    int64_t root_best_nodes = 0;
    // Later root moves that raised alpha in line 1's searches this iteration.
    int     root_best_changes = 0;
    // The product of the last completed iteration's time factors, which a
    // ponderhit applies to the budget it sets, and the one-legal-move cap.
    double  clock_factor = 1.0;
    bool    one_legal_move = false;
    // The longest root search of this `go` and when it began, in seconds, read
    // while TM_Debug is on: a stop tests the clock only as a window returns.
    double  longest_window = 0.0;
    double  longest_window_start = 0.0;
    // The record of the root moves, the line being searched as an index into
    // it, and the iterations completed.
    std::vector<RootMove> root_moves;
    int root_line = 0;
    int root_iterations = 0;
    // The last completed iteration: its first line's PV (empty while a later
    // MultiPV line is searched) and its raw root score.
    Move prev_pv[MAX_PLY];
    int  prev_pv_len = 0;
    int  prev_root_score = 0;

    DiagCounters diag;
#if defined(BASILISK_TUNE) || defined(BASILISK_DIAGNOSTIC)
    DecisionTrace trace;
#endif
#ifdef BASILISK_PRICING
    PruningPrice price;
#endif

    // The kernel's per-ply records and buffers, sized for the deepest line.
    SearchStack stack[MAX_PLY + 2 * STACK_SENTINELS];
    Move pv_table[MAX_PLY][MAX_PLY];
    int  pv_len[MAX_PLY];
    ScoredMove move_buffers[MAX_PLY][2][MoveList::CAPACITY];
};

class Searcher {
public:
    Searcher(TranspositionTable& tt,
             std::atomic_bool& stop_flag,
             InfoCallback info_cb = nullptr,
             std::atomic_bool* ponderhit_flag = nullptr);

    // A single-thread search: this worker is the whole pool.
    SearchResult search(Board board, const SearchLimits& limits);
    // One thread of a pool search.
    SearchResult search(Board board, SearchConfig config, const PoolResources& pool);
    void clear(); // Reset all history (e.g., on ucinewgame)

    // The pool's diagnostic total, printed by thread 0 after the join, when
    // the helpers' counters are complete.
    void print_pool_diag(const std::vector<LargePagePtr<Searcher>>& pool,
                         int thread_count,
                         const std::vector<int>& completed_depths) const;

private:
    SearchShared shared_;
    SearchConfig config_;
    SearchState  state_;

    Evaluator evaluator_;

    // What the clock remembers between the moves of a game.
    root_clock::Memory clock_memory_;

    // The driver's entry to the kernel: searches the root inside [alpha, beta]
    // and returns its score, leaving the line, selective depth and root effort
    // in state_. `searched_depth` is how deep this search goes, `depth` the
    // iteration's.
    int  root_search(int depth, int alpha, int beta, int searched_depth);
    // The kernel's root loop: the record of a root move the search
    // may play (null when the limits forbid it), and its bookkeeping after a
    // search that cost `nodes`, the line taken from the child's table.
    [[nodiscard]] RootMove* root_record_find(Move m);
    void root_record_searched(RootMove& rm, int value, int64_t nodes, bool first, int alpha, int beta);
    // Prepares the kernel for one `go`: the LMR table, history ageing, a clean
    // stack.
    void kernel_begin_search();
    // Forgets everything learned across searches (ucinewgame).
    void kernel_new_game();

    // ---- Driver plumbing ---------------------------------------------------
    // Publish this thread's unpublished node count to the shared counter.
    // Called on every batch boundary and once at search teardown so no node is
    // left unpublished when the pool reads the total.
    void flush_shared_nodes();
    bool   check_stop();
    double elapsed_seconds() const;
    // The time for this move after the last completed iteration [s].
    double move_time() const;
    void   compute_time_limit(const SearchLimits& limits, bool ponder, Color side, int game_ply);
    void   send_info(int depth, int multipv, int score, const std::vector<Move>& line,
                     int64_t nodes, double elapsed);
    int64_t record_node();
    void   record_tbhit(int64_t count = 1);
    int64_t current_nodes() const;
    int64_t current_tbhits() const;
    void   init_root_tablebase_scores(const Board& board);
    int    root_tablebase_score(Move move) const;
    int    root_tablebase_display(Move move) const;
    bool   root_tablebase_allows(Move move) const;
    Move   ponder_from_tt(const Board& root, Move bestmove) const;
    // The counters' read of the table's root move before a window: against the
    // last completed iteration's best, by what the window before it did
    // (0 none, 1 failed low, 2 failed high).
    void   diag_root_tt(int last_window, Move best);
    // The record: every root move the limits allow in generation
    // order, each with a line of one move; and an iteration's start, which saves
    // the last one's scores and lines and takes line 1's for the search to follow.
    void   root_record_init(const Board& board);
    void   root_record_begin_iteration();

    // The node kernel's own state and functions, from here to the end of the
    // class. The driver never names any of them.

    // History tables persist across searches and age between them. Storage
    // lives in CoreHistoryTables, the update policy in
    // search_history_core.cpp.
    CoreHistoryTables hist_;
    // Pawn-history buckets in use, as an index mask (set per search).
    Key pawn_hist_mask_ = PawnHistory::MAX_BUCKETS - 1;

    // The reduction table: scale/128 * ln(i) for a depth or a move count i
    // (entry 0 is 0), rebuilt from the parameters at the start of each search.
    int reductions_[256]{};
    // The root window's width and the iteration's depth, recorded by
    // root_search() for the reduction's window term and the equal-score rule.
    int root_delta_ = 1;
    int root_depth_ = 1;
    // The last completed iteration's raw root score, as root_search() found it.
    int root_score_ = 0;
    // While a null-move cut is being verified, nodes above this ply try no
    // null move (0 otherwise).
    int nmp_min_ply_ = 0;
    // The ply at which a line ends: MAX_PLY, or a test's cap below it.
    int ply_cap_ = MAX_PLY;
    // The positive extension plies a line may take: the iteration's depth, or
    // a test's cap below it.
    [[nodiscard]] int ext_budget() const {
        const int cap = config_.limits.ext_budget_cap;
        return cap > 0 ? std::min(root_depth_, cap) : root_depth_;
    }
    // The base reduction of a move, in 1024ths of a ply: the product of the
    // depth's and the move count's entries, less a share of the node's window
    // against the root's, more when not improving, plus an offset.
    [[nodiscard]] int lmr_reduction(bool improving, int depth, int move_count, int delta, bool pv) const;

    // Every TT store in the search goes through this wrapper, so the same-key
    // telemetry cannot drift out of sync with the store sites.
    void tt_store(Key key, int depth, int score, TTFlag flag, Move m, int ply,
                  int static_eval, bool pv);
    // Every TT read in the kernel likewise (a pricing probe reads its own
    // table beside the engine's).
    // The key the table reads and writes for `b`: the position's.
    Key tt_key(const Board& b) const { return b.position_key(); }
    bool tt_probe(Key key, TTEntry& out) const {
#ifdef BASILISK_PRICING
        if (state_.price.probing())
            return state_.price.probe_tt(shared_.tt, key, out);
#endif
        return shared_.tt.probe_copy(key, out);
    }
#ifdef BASILISK_PRICING
    // Runs `probe` so that the engine's own search cannot tell it ran (see
    // search_pricing.h); returns its value and its node count in `nodes`.
    template<class Probe>
    int isolated_probe(SearchStack* ss, int ply, int64_t& nodes, Probe&& probe);
#endif
    // A TT move as this node may play it: a piece of the side to move on its
    // from-square and a legal move. TT moves have no publication guarantee.
    [[nodiscard]] bool tt_move_playable(Move m) const;

    template<NodeType NT>
    int negamax(int depth, int alpha, int beta, int ply,
                SearchStack* ss, bool cut_node);
    // `checked` marks negamax's own node handed to quiescence (the depth-0
    // drop, razoring): negamax already ran the stop, ply and draw checks.
    template<NodeType NT>
    int quiescence(int alpha, int beta, int ply, int qply, SearchStack* ss,
                   bool checked = false);

    // The one make/unmake pair: every move of the search goes through it, so
    // per-ply bookkeeping attaches in one place. A move also selects the
    // continuation row its successors read. `counted` false is a move made
    // only to read the table one ply down.
    void do_move(SearchStack* ss, Move m, bool counted = true) {
        const Square to = Square(to_sq(m));
        const bool capture_stage = is_capture_stage(*state_.board, m);
        ss->move        = m;
        const Piece piece = state_.board->piece_on(from_sq(m));
        ss->cont_hist   = &hist_.continuation->row[ss->in_check][capture_stage][hist_piece(piece)][to];
        ss->cont_corr   = &hist_.cont_corr->row[hist_piece(piece)][to];
        // The child's cluster is fetched across the rest of the make.
        state_.board->make_move(m, [this](Key key) { shared_.tt.prefetch(key); });
        DIAG_COUNT(++(state_.board->ep_square() != SQ_NONE ? state_.diag.key_corrected
                                                           : state_.diag.key_predicted));
        if (counted)
            count_node();
    }
    // Counts the position a move reached and looks for a reason to stop: the
    // node limit and another thread's stop at every count, the clock every
    // 2048.
    void count_node() {
        record_node();
        if ((state_.nodes & 2047) == 0 || shared_.stop.load(std::memory_order_relaxed))
            check_stop();
    }
    void undo_move(SearchStack* ss, Move m) {
        state_.board->unmake_move(m);
        ss->move = MOVE_NONE;
    }
    void do_null_move(SearchStack* ss) {
        ss->move        = MOVE_NULL;
        ss->cont_hist   = hist_.sentinel_row();
        ss->cont_corr   = hist_.sentinel_corr_row();
        // The null move's key is exact before the make.
        shared_.tt.prefetch(state_.board->key_after_null());
        state_.board->make_null_move();
    }
    void undo_null_move(SearchStack* ss) {
        state_.board->unmake_null_move();
        ss->move = MOVE_NONE;
    }

    // The pawn-history bucket of the current position.
    [[nodiscard]] PawnHistoryBucket& pawn_bucket() {
        return hist_.pawn->bucket[state_.board->pawn_key_value() & pawn_hist_mask_];
    }

#ifdef BASILISK_DIAGNOSTIC
    // The colour that moves at stack record `ss`: every record is one ply,
    // null moves included, so it alternates from the root's side.
    Color shadow_root_side_ = WHITE;
    [[nodiscard]] Color shadow_mover(const SearchStack* ss) const {
        const auto ply = ss - (state_.stack + STACK_SENTINELS);
        return (ply & 1) ? ~shadow_root_side_ : shadow_root_side_;
    }
#endif

    // Training of the quiet histories by a quiet move made from `ss`, of the
    // continuation histories alone, and of the capture history by a capture.
    void update_quiet_histories(SearchStack* ss, Move m, int bonus);
    void update_continuation_histories(SearchStack* ss, Piece piece, Square to, int bonus);
    void update_capture_history(Move m, int bonus);
    // Trains the parent's quiet move by how far it moved the static eval in
    // its favour.
    void update_parent_by_eval_difference(SearchStack* ss, int eval_diff, bool tt_hit);

    // Continuation history of a (piece, to) pair one, two and four plies on,
    // the last at half weight.
    int  cont_hist_score(const SearchStack* ss, int piece, Square to) const;

    // At node exit: the training by a move that raised alpha, against the
    // quiets and captures searched before it, and the parent's move's reward
    // when the node failed low.
    void update_all_stats(SearchStack* ss, Move best, Move tt_move,
                          const SearchedMoves& quiets, const SearchedMoves& captures,
                          int depth, bool pv_node);
    void update_fail_low_parent(SearchStack* ss, int depth, int best_score);

    // Correction history: the weighted correction of the node at `ss` in
    // 131072ths of an evaluation unit, and its training.
    int  correction_value(const SearchStack* ss) const;
    void update_correction_history(SearchStack* ss, int bonus);
    // A drawn-position verdict of the evaluator takes no correction: it has no
    // error to correct. A verdict is a 0, so only a 0 is asked about.
    int corrected_eval(int raw_eval, int correction) {
        if (raw_eval == 0 && evaluator_.draw_verdict(*state_.board)) return 0;
        return std::clamp(raw_eval + correction / 131072,
                          -(tablebaseWinInMaxPly - 1), tablebaseWinInMaxPly - 1);
    }
};
