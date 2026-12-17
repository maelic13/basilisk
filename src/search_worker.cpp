#include "search_worker.h"
#include "constants.h"
#include "search_b5.h"
#include "syzygy.h"
#include <algorithm>
#include <bit>
#include <format>
#include <array>
#include <atomic>
#include <cassert>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <exception>
#include <functional>
#include <memory>
#include <mutex>
#include <ratio>
#include <sstream>
#include <string>
#include <system_error>
#include <thread>
#include <utility>
#include <vector>

// ---- Constructor -----------------------------------------------------------

Searcher::Searcher(TranspositionTable& tt,
                   std::atomic_bool& stop_flag,
                   InfoCallback info_cb,
                   std::atomic_bool* ponderhit_flag)
    : shared_{tt, stop_flag, ponderhit_flag, std::move(info_cb), {}}
    , evaluator_()
{
    // hist_ constructs cleared (history_core.h); clear() also resets the age counter.
    clear();
}

void Searcher::clear() {
    kernel_new_game();
    clock_memory_ = root_clock::Memory{};
}

// ---- Time management -------------------------------------------------------

void Searcher::compute_time_limit(const SearchLimits& limits, bool ponder, Color side,
                                  int game_ply) {
    state_.soft_limit = 0.0;
    state_.hard_limit = 0.0;

    if (limits.infinite || ponder) return;
    if (limits.movetime > 0) {
        // Fixed movetime: use the full movetime as the hard limit. GUIs and
        // adjudicators tolerate ~10% over nominal, and movetime games never
        // forfeit on time the way clock play does, so subtracting overhead
        // here only costs depth for no safety gain.
        state_.hard_limit = std::max(1, limits.movetime) / 1000.0;
        return;
    }

    // Logarithmic-time-left, increment- and ply-aware clock budget in
    // Stockfish's shape, shared with Rarog so both engines carry the same
    // proven formula and time-safety reserve.
    const double time     = std::max(0, (side == WHITE) ? limits.wtime : limits.btime);
    const double inc      = (side == WHITE) ? limits.winc : limits.binc;
    const double overhead = limits.overhead;

    // Clock play is on when the `go` named a clock, or either side has a clock
    // or an increment, as in Stockfish; without one, a depth, node or mate
    // limit bounds the search. An own clock of zero with no increment takes
    // the formula below, whose floors give it a budget of one millisecond,
    // not an unbounded one.
    if (!limits.clock && limits.wtime <= 0 && limits.btime <= 0 && limits.winc <= 0
        && limits.binc <= 0)
        return;

    const bool   explicit_mtg = limits.movestogo > 0;
    const double mtg = explicit_mtg ? std::min(limits.movestogo, 50) : 50.0;

    // SF: timeLeft = max(1, time + inc*(mtg-1) - overhead*(2+mtg))
    double time_left = std::max(1.0,
        time + inc * (mtg - 1.0) - overhead * (2.0 + mtg));

    const double ply = static_cast<double>(std::max(0, game_ply));

    double opt_scale, max_scale;
    if (explicit_mtg) {
        // Explicit movestogo branch (SF timeman.cpp)
        opt_scale = std::min((0.88 + ply / 116.4) / mtg, 0.88 * time / time_left);
        max_scale = 1.3 + 0.11 * mtg;
    } else if (limits.params.tm_form == 1) {
        const double other = std::max(0, (side == WHITE) ? limits.btime : limits.wtime);
        const root_clock::Scales scales = root_clock::sudden_death(
            time, other, inc, overhead, std::max(0, game_ply), limits.params.tm_behind, clock_memory_);
        time_left = scales.left;
        opt_scale = scales.optimum;
        max_scale = scales.maximum;
    } else {
        // Sudden death / increment branch (SF timeman.cpp)
        const double log_t     = std::log10(std::max(time_left / 1000.0, 1e-9));
        const double opt_const = std::min(0.0029869 + 0.00033554 * log_t, 0.004905);
        const double max_const = std::max(3.3744 + 3.0608 * log_t, 3.1441);
        opt_scale = std::min(0.012112 + std::pow(std::max(ply + 3.22713, 0.0), 0.46866) * opt_const,
                             0.19404 * time / time_left);
        max_scale = std::min(6.873, max_const + ply / 12.352);
    }

    double optimum_ms = std::max(opt_scale * time_left, 1.0);
    // SF: maximum = max(optimum, min(0.8097*time - overhead, maxScale*optimum))
    double maximum_ms = std::max(
        std::min(0.8097 * time - overhead, max_scale * optimum_ms),
        optimum_ms);

    // Thinking on the opponent's time pays part of each move.
    if (limits.params.tm_form == 1 && !explicit_mtg && limits.ponder_option)
        optimum_ms *= 1.25;

    // Overall budget multipliers, tunable; the defaults are a no-op.
    optimum_ms *= limits.params.tm_opt_mult / 100.0;
    maximum_ms *= limits.params.tm_max_mult / 100.0;

    // Time-safety reserve. The maximum above leaves only about 19% of the
    // clock plus one move overhead unused, a few milliseconds when time is
    // short, while the wall time the GUI charges also includes the dispatch
    // latency before our clock starts and the latency of bestmove reaching
    // it. Two move overheads cover that at one thread, where the stop poll
    // (every 2048 nodes) lands within a millisecond. Under multi-thread
    // scheduler contention the poll stretches to tens of milliseconds and the
    // hard cap can be overrun by the difference: Rarog measured 10 forfeits in
    // 240 games at four threads, and a flat extra 30 ms took it to 0 in 103
    // (a finer timer was measured not to be the fix). The reserve binds only
    // in a low-time scramble; at one thread the budget is unchanged.
    const double smp_reserve  = (config_.thread_count > 1) ? 30.0 : 0.0;
    const double reserve      = 2.0 * overhead + smp_reserve;
    const double hard_ceiling = std::max(time - reserve, 1.0);
    maximum_ms = std::min(maximum_ms, hard_ceiling);
    optimum_ms = std::min(optimum_ms, maximum_ms);

    state_.soft_limit = optimum_ms / 1000.0;
    state_.hard_limit = maximum_ms / 1000.0;
}

double Searcher::move_time() const {
    double total = state_.soft_limit * state_.clock_factor;
    if (state_.one_legal_move)
        total = std::min(total, root_clock::kOneMoveMs / 1000.0);
    return std::min(total, state_.hard_limit);
}

double Searcher::elapsed_seconds() const {
    using namespace std::chrono;
    return duration<double>(steady_clock::now() - state_.start_time).count();
}

// The shared node count is published in batches instead of one atomic add
// per node per thread on a single cache line. The batch is a power of two so
// the test is a mask; the node limit's granularity across threads is the
// batch, which every engine that batches accepts. A single-thread search has
// no pool counter and never enters this path.
static constexpr int64_t sharedNodeBatch = 1024;
static_assert((sharedNodeBatch & (sharedNodeBatch - 1)) == 0,
              "sharedNodeBatch must be a power of two (the flush test is a mask)");


void Searcher::flush_shared_nodes() {
    if (!shared_.pool.nodes)
        return;
    const int64_t pending = state_.nodes - state_.shared_nodes_flushed;
    if (pending <= 0)
        return;
    state_.shared_nodes_flushed = state_.nodes;
    state_.shared_nodes_total =
        shared_.pool.nodes->fetch_add(pending, std::memory_order_relaxed) + pending;
}

int64_t Searcher::record_node() {
    ++state_.nodes;
    if (shared_.pool.nodes) {
        if ((state_.nodes & (sharedNodeBatch - 1)) == 0)
            flush_shared_nodes();
        // The node LIMIT is still checked every node, against the last
        // published pool total plus this thread's unpublished nodes. That
        // estimate is a lower bound on the true total (other threads hold
        // unpublished nodes of their own) and is exact immediately after a
        // flush — so `go nodes N` keeps roughly its old accuracy, which
        // checking only at batch boundaries would NOT: a limit smaller than
        // one batch would have been missed entirely and overshot ~10x.
        // The comparison is local arithmetic; the atomic is what got batched.
        const int64_t estimate = state_.shared_nodes_total + (state_.nodes - state_.shared_nodes_flushed);
        if (state_.nodes_limit > 0 && estimate >= state_.nodes_limit && state_.first_iteration_done)
            state_.stopped = true;
        return estimate;
    }
    if (state_.nodes_limit > 0 && state_.nodes >= state_.nodes_limit && state_.first_iteration_done)
        state_.stopped = true;
    return state_.nodes;
}

void Searcher::record_tbhit(int64_t count) {
    if (count <= 0)
        return;
    state_.tb_hits += count;
    if (shared_.pool.tbhits)
        shared_.pool.tbhits->fetch_add(count, std::memory_order_relaxed);
}

int64_t Searcher::current_nodes() const {
    return shared_.pool.nodes
        ? shared_.pool.nodes->load(std::memory_order_relaxed)
        : state_.nodes;
}

int64_t Searcher::current_tbhits() const {
    return shared_.pool.tbhits
        ? shared_.pool.tbhits->load(std::memory_order_relaxed)
        : state_.tb_hits;
}

bool Searcher::check_stop() {
    if (state_.stopped) return true;
    if (!state_.first_iteration_done) return false;

    if (shared_.stop.load(std::memory_order_acquire)) {
        state_.stopped = true;
        return true;
    }

    if (state_.pondering && shared_.ponderhit && shared_.ponderhit->load(std::memory_order_acquire)) {
        state_.pondering = false;
        // The budget is the root's, as at the search's start: the board here
        // is whichever node saw the flag, deeper by a varying number of plies.
        compute_time_limit(config_.limits, false, state_.root_side, state_.root_game_ply);
        const double ponder_limit = config_.limits.params.tm_form == 1 ? move_time() : state_.soft_limit;
        if (state_.soft_limit > 0.0 && elapsed_seconds() >= ponder_limit) {
            state_.stopped = true;
            return true;
        }
    }

    if (state_.hard_limit > 0.0 && elapsed_seconds() >= state_.hard_limit) {
        state_.stopped = true;
        return true;
    }
    if (state_.nodes_limit > 0 && current_nodes() >= state_.nodes_limit) {
        state_.stopped = true;
        return true;
    }
    return false;
}


// ---- UCI info ---------------------------------------------------------------

// The pool section, printed by thread 0 after the join (its own search and
// per-thread lines finish before the helpers do), so it appends rather than
// replacing anything. Emitted only at Threads > 1.
void Searcher::print_pool_diag(const std::vector<LargePagePtr<Searcher>>& pool,
                               int thread_count,
                               const std::vector<int>& completed_depths) const {
    if (!shared_.info || !config_.limits.diag || thread_count <= 1) return;

    DiagCounters total;
    const int counted = std::min<int>(thread_count, static_cast<int>(pool.size()));
    for (int i = 0; i < counted; ++i)
        total.add(pool[static_cast<size_t>(i)]->state_.diag);
    ::print_pool_diag(state_.diag, total, thread_count, completed_depths, shared_.info);
}

void Searcher::send_info(int depth, int multipv, int score, const std::vector<Move>& line,
                         int64_t total_nodes, double elapsed) {
    std::vector<Move> pv_moves = legal_line(*state_.board, line);

    // Stockfish-style tablebase PV extension. With no clock or movetime it
    // runs on every line, unbounded, as in Stockfish's analysis mode. Under
    // time control only the final line is extended (Engine), once per move and
    // within half the Move Overhead, because Basilisk prints a line at every
    // depth. A line that ends in a fifty-move draw shows the draw.
    //
    // Only at one thread: the extension's root probes are documented as not
    // thread safe (Fathom's tb_probe_root), and helpers probe WDL in search
    // meanwhile. With helpers the final line is extended after they join.
    if (!pv_moves.empty() && is_tablebase_decisive(score) && Syzygy::enabled()
        && config_.thread_count == 1
        && config_.limits.movetime <= 0 && !config_.limits.clock
        && config_.limits.wtime <= 0 && config_.limits.btime <= 0) {
        Syzygy::PvExtension ext = Syzygy::extend_pv(
            *state_.board, pv_moves, config_.limits.syzygy_50_move_rule,
            config_.limits.syzygy_probe_limit, [] { return false; });
        pv_moves = std::move(ext.pv);
        if (ext.ends_in_draw)
            score = 0;
    }

    if (shared_.info) {
        shared_.info(format_info_line(ScoreScale(*state_.board), config_.limits.show_wdl,
                                  depth, state_.sel_depth, multipv, score, {}, total_nodes, elapsed,
                                  current_tbhits(), shared_.tt.hashfull(), pv_moves));
        if (multipv == 1 && !pv_moves.empty())
            state_.last_line_move = pv_moves.front();
    }
}

void Searcher::init_root_tablebase_scores(const Board& board) {
    (void) board;
    state_.root_tb_moves = config_.limits.syzygy_root_moves;
    state_.tb_probe_in_search = state_.root_tb_moves.empty()
        || (!state_.root_tb_moves.front().used_dtz && state_.root_tb_moves.front().score > 0);
    if (!state_.root_tb_moves.empty() && config_.thread_id == 0)
        record_tbhit(static_cast<int64_t>(state_.root_tb_moves.size()));
}

int Searcher::root_tablebase_score(Move move) const {
    for (const auto& entry : state_.root_tb_moves) {
        if (entry.bestmove == move)
            return entry.score;
    }
    return VALUE_NONE;
}

int Searcher::root_tablebase_display(Move move) const {
    for (const auto& entry : state_.root_tb_moves) {
        if (entry.bestmove == move)
            return entry.display;
    }
    return VALUE_NONE;
}

bool Searcher::root_tablebase_allows(Move move) const {
    if (state_.root_tb_moves.empty())
        return true;
    return root_tablebase_score(move) != VALUE_NONE;
}

Move Searcher::ponder_from_tt(const Board& root, Move bestmove) const {
    if (!is_legal_move_on_board(root, bestmove))
        return MOVE_NONE;

    Board child = root;
    child.make_move(bestmove);

    TTEntry entry{};
    if (!shared_.tt.probe_copy(tt_key(child), entry))
        return MOVE_NONE;

    const Move ponder = move_from_tt(entry.move16);
    return is_legal_move_on_board(child, ponder) ? ponder : MOVE_NONE;
}


void Searcher::diag_root_tt([[maybe_unused]] int last_window, [[maybe_unused]] Move best) {
    TTEntry entry{};
    if (!shared_.tt.probe_copy(tt_key(*state_.board), entry))
        return;
    [[maybe_unused]] const bool mismatch = move_from_tt(entry.move16) != best;
    if (last_window == 0) {
        DIAG_COUNT(++state_.diag.root_tt_probe_first);
        DIAG_COUNT(state_.diag.root_tt_mismatch_first += mismatch);
    } else if (last_window == 1) {
        DIAG_COUNT(++state_.diag.root_tt_probe_fl);
        DIAG_COUNT(state_.diag.root_tt_mismatch_fl += mismatch);
    } else {
        DIAG_COUNT(++state_.diag.root_tt_probe_fh);
        DIAG_COUNT(state_.diag.root_tt_mismatch_fh += mismatch);
    }
}

void Searcher::root_record_init(const Board& board) {
    state_.root_moves.clear();
    state_.root_line = 0;
    state_.root_iterations = 0;
    MoveList legal;
    board.gen_legal(legal);
    int ordinal = 0;
    for (Move m : legal) {
        if (!move_in_root_moves(m, config_.limits.root_moves) || !root_tablebase_allows(m))
            continue;
        const int place = ordinal++;
        if (config_.root_filter_index >= 0
            && place % config_.root_filter_count != config_.root_filter_index)
            continue;
        RootMove& rm = state_.root_moves.emplace_back();
        rm.move = m;
        rm.tb_rank = root_tablebase_ordering_score(state_.root_tb_moves, m);
        // Reserved here so that nothing below the root allocates.
        rm.pv.reserve(MAX_PLY);
        rm.previous_pv.reserve(MAX_PLY);
        rm.pv.push_back(m);
    }
}

void Searcher::root_record_begin_iteration() {
    state_.root_line = 0;
    for (RootMove& rm : state_.root_moves) {
        rm.previous_score = rm.score;
        rm.previous_pv = rm.pv;
    }
    // Line 1's last score, the input of the rules that read it, and its line,
    // which the iteration follows. Before an iteration completed there is
    // neither, whatever the records hold.
    state_.prev_pv_len = 0;
    state_.prev_root_score = 0;
    if (state_.root_iterations > 0 && !state_.root_moves.empty()) {
        const RootMove& line = state_.root_moves.front();
        state_.prev_pv_len = std::min<int>(static_cast<int>(line.previous_pv.size()), MAX_PLY);
        std::copy_n(line.previous_pv.begin(), state_.prev_pv_len, state_.prev_pv);
        state_.prev_root_score = line.previous_score;
    }
}

// ---- Iterative deepening ---------------------------------------------------

SearchResult Searcher::search(Board board, const SearchLimits& limits) {
    SearchConfig config;
    config.limits = limits;
    return search(std::move(board), std::move(config), PoolResources{});
}

SearchResult Searcher::search(Board board, SearchConfig config, const PoolResources& pool) {
    config.root_filter_count = std::max(1, config.root_filter_count);
    if (config.root_filter_index < 0 || config.root_filter_index >= config.root_filter_count)
        config.root_filter_index = -1;
    config.thread_id = std::max(0, config.thread_id);
    config_ = std::move(config);
    shared_.pool = pool;
    const SearchLimits& limits = config_.limits;

    state_.board        = &board;
    state_.nodes        = 0;
    state_.tb_hits      = 0;
    state_.nodes_limit  = limits.nodes;
    state_.shared_nodes_flushed = 0;
    state_.shared_nodes_total   = 0;
    state_.sel_depth    = 0;
    state_.stopped      = false;
    state_.first_iteration_done = false;
    state_.last_line_move = MOVE_NONE;
    state_.longest_window = 0.0;
    state_.longest_window_start = 0.0;
    state_.pondering    = limits.ponder;
    state_.root_side    = board.turn();
#if defined(BASILISK_TUNE) || defined(BASILISK_DIAGNOSTIC)
    state_.trace.start(limits.decision_trace && limits.diag && shared_.info
                       && config_.thread_count == 1 && config_.thread_id == 0
                       && (limits.trace_root || limits.root_moves.size() == 1),
                       limits.trace_root);
    if (limits.decision_trace && shared_.info && !state_.trace.enabled())
        shared_.info("info string trace error requires Diag=true Threads=1 and exactly one searchmoves root");
    // Pricing probes restore a single thread's state; the trace would record
    // the probes' decisions.
    const bool pricing = limits.pricing_every > 0 && config_.thread_count == 1
                      && !state_.trace.enabled();
    state_.price.start(pricing ? limits.pricing_every : 0);
    if (limits.pricing_every > 0 && !pricing && shared_.info)
        shared_.info("info string price error requires Threads=1 and no DecisionTrace");
#endif

    // The clock starts at the `go`-receipt instant the protocol captured, not
    // at the worker's entry, so elapsed_seconds() counts the dispatch and
    // thread-handoff latency the GUI already charges (measured up to about
    // 20 ms at bullet under load). Internal callers leave go_recv_time unset
    // and the clock starts now, so bench is unaffected.
    state_.start_time = (limits.go_recv_time.time_since_epoch().count() != 0)
                ? limits.go_recv_time
                : std::chrono::steady_clock::now();
    state_.root_game_ply = 2 * (board.fullmove() - 1) + (board.turn() == BLACK ? 1 : 0);
    compute_time_limit(limits, limits.ponder, board.turn(), state_.root_game_ply);

    if (config_.update_tt_age)
        shared_.tt.new_search();
    kernel_begin_search();

    std::memset(state_.pv_len, 0, sizeof(state_.pv_len));
    state_.prev_pv_len = 0;
    state_.prev_root_score = 0;
    init_root_tablebase_scores(board);
    state_.root_ordering = RootOrdering{&state_.root_tb_moves, shared_.pool.root_table};
    root_record_init(board);

    SearchResult result;
    int prev_score      = 0;
    Move prev_best      = MOVE_NONE;
    int  best_stability = 0;   // how many consecutive depths best move hasn't changed
    double best_move_changes = 0.0;  // decaying count of root best-move flips

    // TmForm 1. Only the main thread owns a clock, and a ponder search keeps the
    // factors up to date for the ponderhit that gives it one.
    const bool donor_clock = limits.params.tm_form == 1 && config_.thread_id == 0
                          && !limits.infinite && limits.movetime <= 0
                          && (limits.clock || limits.wtime > 0 || limits.btime > 0
                              || limits.winc > 0 || limits.binc > 0);
    const int first_score = clock_memory_.last_score == kRootScoreNone ? 0 : clock_memory_.last_score;
    int    recent_scores[4] = {first_score, first_score, first_score, first_score};
    Move   first_move      = MOVE_NONE;
    int    last_change     = 0;     // the iteration at which the first move last changed
    double root_changes    = 0.0;   // decaying count of root moves that raised alpha late
    double settled         = 1.0;
    bool   deepen          = true;  // the next iteration goes a ply deeper
    int    held            = 0;     // iterations that did not
    bool   stop_after_iteration = false;
    int    answer_score    = kRootScoreNone;
    int    answer_average  = kRootScoreNone;
    state_.clock_factor    = 1.0;

    int max_depth = limits.infinite ? MAX_SEARCH_DEPTH
                  : std::min(limits.depth, MAX_SEARCH_DEPTH);

    // A root with no legal move is decided: report it once, as Stockfish does,
    // and search nothing. `bestmove` (0000) still waits for `stop` under
    // `infinite` or `ponder`; that is the caller's.
    {
        MoveList root_legal;
        board.gen_legal(root_legal);
        state_.one_legal_move = root_legal.size() == 1;
        if (root_legal.size() == 0) {
            const bool mated = board.is_in_check();
            result.score = mated ? -MATE_SCORE : 0;
            if (shared_.info)
                shared_.info(mated ? "info depth 0 score mate 0" : "info depth 0 score cp 0");
            max_depth = 0;
        }
    }

    // MultiPV: the main thread reports up to `multipv` lines, never more than
    // the root moves the search may play; helpers search one.
    state_.multipv_lines = 1;
    if (limits.multipv > 1 && config_.thread_id == 0) {
        MoveList root_legal;
        board.gen_legal(root_legal);
        int allowed = 0;
        for (Move m : root_legal)
            if (move_in_root_moves(m, limits.root_moves) && root_tablebase_allows(m))
                ++allowed;
        state_.multipv_lines = std::clamp(allowed, 1, limits.multipv);
    }

    int start_depth = 1;
    state_.diag.reset();         // fresh diagnostic counters per `go`
#ifdef BASILISK_DIAGNOSTIC
    shadow_root_side_ = board.turn();
    hist_.shadow->reset_reads();
#endif
    evaluator_.diag_lazy = config_.limits.diag;
    evaluator_.lazy_fires = evaluator_.lazy_sign_flips = 0;
    evaluator_.lazy_margin_crossings = 0;
    evaluator_.lazy_absdelta_sum = evaluator_.lazy_absdelta_max = 0;
    // Speed telemetry, fresh per `go`. The Board counters are reset through
    // state_.board because the Board arrived by value from a caller whose own
    // counters may be stale.
    evaluator_.eval_calls = 0;
    evaluator_.pawn_probes = evaluator_.pawn_hits = 0;
    evaluator_.rebuild_clamps = 0;
    evaluator_.queenless_evals = evaluator_.passers_seen = 0;
    for (auto& audit : evaluator_.lazy_exit_audit)
        audit = Evaluator::LazyExitAudit{};
#ifdef BASILISK_TUNE
    evaluator_.diag_endgames = config_.limits.diag;
    evaluator_.endgame_occurrence.reset();
#endif
    if (state_.board)
        state_.board->reset_diag_counters();

    if (config_.thread_id > 0 && max_depth > 2)
        start_depth = 1 + (config_.thread_id % 2);

    // One root search, with the longest timed for TM_Debug. A stopped search
    // counts: it is the think the stop's test did not reach.
    auto search_window = [&](int window_depth, int window_alpha, int window_beta, int searched_depth) {
        const double began = limits.tm_debug ? elapsed_seconds() : 0.0;
        const int window_score = root_search(window_depth, window_alpha, window_beta, searched_depth);
        if (limits.tm_debug && elapsed_seconds() - began > state_.longest_window) {
            state_.longest_window = elapsed_seconds() - began;
            state_.longest_window_start = began;
        }
        return window_score;
    };

    int last_best_score = kRootScoreNone;
    std::vector<Move> last_best_pv;

    for (int depth = start_depth; depth <= max_depth && !state_.stopped; depth++) {
        state_.pv_len[0] = 0;
        state_.sel_depth = 0;
        state_.root_depth_nodes = 0;
        state_.root_best_nodes = 0;
        state_.root_best_effort = 0;
        state_.root_best_changes = 0;
        root_record_begin_iteration();
        // Past the share of the move's time where a deeper iteration could finish,
        // the same depth again costs little and can still change the move.
        if (!deepen)
            ++held;
        const int searched_depth = root_clock::held_depth(depth, held);
        int score;
        [[maybe_unused]] bool windowed = false;

        // A long iteration whose window fails reports the bound it proved,
        // with the line that failed high, or the previous line on a fail low.
        // At a tablebase root the line's move shows its tablebase score,
        // without a bound, as the depth lines do.
        auto bound_line = [&](int bound_score, bool lower) {
            if (!shared_.info || elapsed_seconds() <= config_.limits.bound_line_after)
                return;
            std::vector<Move> line = result.pv;
            if (lower && state_.pv_len[0] > 0)
                line.assign(state_.pv_table[0], state_.pv_table[0] + std::clamp(state_.pv_len[0], 0, MAX_PLY));
            line = legal_line(*state_.board, line);
            const int tb_display = line.empty() ? VALUE_NONE : root_tablebase_display(line.front());
            const bool tb_root = tb_display != VALUE_NONE;
            shared_.info(format_info_line(ScoreScale(*state_.board), limits.show_wdl,
                                      depth, state_.sel_depth, 1,
                                      tb_root ? tb_display : bound_score,
                                      tb_root ? "" : (lower ? "lowerbound" : "upperbound"),
                                      current_nodes(), elapsed_seconds(), current_tbhits(),
                                      shared_.tt.hashfull(), line));
            if (!line.empty())
                state_.last_line_move = line.front();
        };
        // Past the optimum, a fail-high on the move the last iteration chose
        // only proves that move better than the window expected: play it rather
        // than spend the rest of the budget measuring by how much. A rising
        // score in a won ending otherwise re-searches at full depth until the
        // hard maximum. The iteration is discarded as on any stop, so the move
        // played is that iteration's, and it is this one.
        auto fail_high_stop = [&]() {
            if (state_.soft_limit > 0.0 && !state_.pondering && config_.thread_id == 0
                && state_.pv_len[0] > 0 && state_.pv_table[0][0] == result.bestmove
                && limits.params.b5_fail_high_stop > 0
                && elapsed_seconds() >= root_clock::fail_high_limit(
                       state_.soft_limit, donor_clock ? move_time() : 0.0, limits.params.b5_fail_high_stop)) {
                DIAG_COUNT(++state_.diag.fhstop_fired);
                state_.stopped = true;
                return true;
            }
            return false;
        };

        // The window of the line's own record: around its average, as wide as
        // its scores are large. There is no give-up hatch: a window wide enough
        // to give up on is open from its first search. Only line 1 prints its
        // bounds and can end the search on a fail high.
        auto search_line_window = [&]() {
            const bool line_one = state_.root_line == 0;
            const RootMove& line = state_.root_moves[static_cast<size_t>(state_.root_line)];
            int64_t width = b5::first_width(limits.params.b5_asp_base, config_.thread_id, line.mean_sq,
                                            limits.params.b5_asp_msq_div);
            int delta = b5::width_delta(width);
            b5::RootWindow window = b5::first_window(line.average, delta);
            DIAG_COUNT(++state_.diag.asp_windows);
            [[maybe_unused]] int last_window = 0;
            int line_score;
            while (true) {
                if (line_one)
                    DIAG_COUNT(diag_root_tt(last_window, result.bestmove));
                [[maybe_unused]] const int64_t window_nodes = state_.nodes;
                line_score = search_window(depth, window.alpha, window.beta, searched_depth);
                if (state_.stopped) break;
                DIAG_COUNT(state_.diag.asp_nodes_windowed += state_.nodes - window_nodes);
                DIAG_COUNT(state_.diag.asp_nodes_failed
                           += (line_score <= window.alpha || line_score >= window.beta)
                                  ? state_.nodes - window_nodes : 0);
                DIAG_COUNT(state_.diag.asp_fail_high_research_nodes
                           += last_window == 2 ? state_.nodes - window_nodes : 0);
                if (line_score <= window.alpha) {
                    if (line_one)
                        bound_line(line_score, false);
                    last_window = 1;
                    DIAG_COUNT(++state_.diag.asp_fail_low);
                    DIAG_COUNT(++state_.diag.asp_researches);
                    window = b5::after_fail_low(window, line_score, delta);
                } else if (line_score >= window.beta) {
                    if (line_one)
                        bound_line(line_score, true);
                    last_window = 2;
                    DIAG_COUNT(++state_.diag.asp_fail_high);
                    if (line_one && fail_high_stop())
                        break;
                    DIAG_COUNT(++state_.diag.asp_researches);
                    window = b5::after_fail_high(window, line_score, delta);
                } else {
                    break;
                }
                width = b5::grow_width(width, limits.params.b5_asp_growth);
                delta = b5::width_delta(width);
            }
            return line_score;
        };

        if (limits.root_alpha != limits.root_beta) {
            score = search_window(depth, limits.root_alpha, limits.root_beta, searched_depth);
        } else if (depth <= KLIT(asp_min_depth) || std::abs(prev_score) >= MATE_SCORE - MAX_PLY) {
            score = search_window(depth, -INF_SCORE, INF_SCORE, searched_depth);
        } else if (!state_.root_moves.empty()) {
            windowed = true;
            score = search_line_window();
        } else {
            windowed = true;
            int delta = config_.limits.params.aspiration_delta;
            int asp_a = prev_score - delta;
            int asp_b = prev_score + delta;
            DIAG_COUNT(++state_.diag.asp_windows);
            [[maybe_unused]] int last_window = 0;
            while (true) {
                DIAG_COUNT(diag_root_tt(last_window, result.bestmove));
                [[maybe_unused]] const int64_t window_nodes = state_.nodes;
                // Full depth on every re-search. Stockfish re-searches
                // shallower after each fail high; here that read WAC 137 -> 119
                // against a floor of 130 and raised re-searches 1305 -> 1450,
                // because a root failing high is often a tactical shot that a
                // shallower search misses (BAS-D17).
                score = search_window(depth, asp_a, asp_b, searched_depth);
                if (state_.stopped) break;
                DIAG_COUNT(state_.diag.asp_nodes_windowed += state_.nodes - window_nodes);
                DIAG_COUNT(state_.diag.asp_nodes_failed
                           += (score <= asp_a || score >= asp_b) ? state_.nodes - window_nodes : 0);
                DIAG_COUNT(state_.diag.asp_fail_high_research_nodes
                           += last_window == 2 ? state_.nodes - window_nodes : 0);
                if (score <= asp_a) {
                    bound_line(score, false);
                    last_window = 1;
                    DIAG_COUNT(++state_.diag.asp_fail_low);
                    DIAG_COUNT(++state_.diag.asp_researches);
                    // Only alpha moves, and delta grows by half. Pulling beta
                    // to the window's midpoint on a fail low, as Stockfish does,
                    // raised re-searches 1305 -> 1342 here because the tighter
                    // window fails again (18 positions deeper, 19 shallower);
                    // its slower growth, delta/4 + 5, measured -0.243 ply
                    // (BAS-D16).
                    asp_a  = std::max(score - delta, -INF_SCORE);
                    delta += delta / 2;
                } else if (score >= asp_b) {
                    bound_line(score, true);
                    last_window = 2;
                    DIAG_COUNT(++state_.diag.asp_fail_high);
                    if (fail_high_stop())
                        break;
                    DIAG_COUNT(++state_.diag.asp_researches);
                    asp_b  = std::min(score + delta, INF_SCORE);
                    delta += delta / 2;
                } else {
                    break;
                }
                if (delta >= 900) {
                    DIAG_COUNT(++state_.diag.asp_giveup);
                    DIAG_COUNT(++state_.diag.asp_researches);
                    asp_a = -INF_SCORE;
                    asp_b =  INF_SCORE;
                    [[maybe_unused]] const int64_t giveup_nodes = state_.nodes;
                    score = search_window(depth, asp_a, asp_b, searched_depth);
                    DIAG_COUNT(state_.diag.asp_nodes_giveup += state_.nodes - giveup_nodes);
                    break;
                }
            }
        }

        // A stop is taken only once an iteration is complete (check_stop), so
        // the first iteration always stands: a stop at any time answers with
        // a searched move, never a cut first iteration's or the first legal
        // one.
        if (state_.stopped) break;
        state_.first_iteration_done = true;
        const int64_t line_one_nodes = state_.nodes;

        if (state_.root_depth_nodes > 0)
            state_.root_best_effort = static_cast<int>(
                std::min<int64_t>(100, state_.root_best_nodes * 100 / state_.root_depth_nodes));
        DIAG_COUNT(state_.diag.root_effort_hi
                   += windowed && state_.root_best_effort >= limits.params.tm_effort_hi);
        DIAG_COUNT(state_.diag.root_effort_lo
                   += windowed && state_.root_best_effort <= limits.params.tm_effort_lo);

        // A proven mate stands against an iteration that lost it: the previous
        // line and score are kept.
        if (!state_.root_moves.empty() && state_.root_moves.front().score != kRootScoreNone) {
            const auto kept = std::find_if(state_.root_moves.begin(), state_.root_moves.end(), [&](const RootMove& rm) {
                return !last_best_pv.empty() && rm.move == last_best_pv.front();
            });
            if (b5::forgotten_mate(last_best_score, state_.root_moves.front().score)
                && kept != state_.root_moves.end()) {
                std::rotate(state_.root_moves.begin(), kept, kept + 1);
                state_.root_moves.front().score = last_best_score;
                state_.root_moves.front().pv = last_best_pv;
                score = last_best_score;
            } else {
                last_best_score = state_.root_moves.front().score;
                last_best_pv = state_.root_moves.front().pv;
            }
        }

        // The iteration's first line: the record's, whose first entry a stop at
        // depth 1 may have left without a score.
        const Move* best_line = state_.pv_table[0];
        int best_line_len = 0;
        if (!state_.root_moves.empty() && state_.root_moves.front().score != kRootScoreNone) {
            best_line = state_.root_moves.front().pv.data();
            best_line_len = static_cast<int>(state_.root_moves.front().pv.size());
        }

        // Track best-move stability for adaptive soft time limit
        Move cur_best = best_line_len > 0 ? best_line[0] : MOVE_NONE;

        int reported_score = score;
        if (cur_best != MOVE_NONE) {
            const int tb_score = root_tablebase_display(cur_best);
            if (tb_score != VALUE_NONE)
                reported_score = tb_score;
        }

        int prev_score_saved = prev_score;
        prev_score = score;
        // Decaying best-move-change signal (Stockfish's totBestMoveChanges):
        // halved each iteration, a flip adds one. It extends time when the root
        // best move is thrashing, complementing stability_scale, which only
        // shrinks time when the move is stable.
        best_move_changes *= 0.5;
        if (cur_best == prev_best)
            best_stability++;
        else {
            best_stability = 0;
            prev_best      = cur_best;
            if (depth > 1)
                best_move_changes += 1.0;
        }

        if (best_line_len > 0) {
            result.bestmove   = best_line[0];
            result.pondermove = best_line_len > 1 ? best_line[1] : MOVE_NONE;
            result.pv.assign(best_line, best_line + best_line_len);
            if (result.pondermove == MOVE_NONE)
                result.pondermove = ponder_from_tt(board, result.bestmove);
        }
        result.score = reported_score;
        result.depth = depth;
        if (best_line_len > 0)
            state_.sel_depth = state_.root_moves.front().sel_depth;
        result.seldepth = state_.sel_depth;

        // The table is given the raw `score`, not the tablebase-corrected
        // `reported_score` that goes out over UCI: its scores order root moves
        // for the next iteration and the helper threads, and a tablebase
        // verdict carries no ordering information. The asymmetry is deliberate.
        if (shared_.pool.root_table && result.bestmove != MOVE_NONE)
            shared_.pool.root_table->update(result.bestmove, result.pondermove, depth, score);

        // The first line's own PV, before any later line overwrites the table.
        const std::vector<Move> first_line(best_line, best_line + best_line_len);

        // MultiPV lines 2..N: each is the best of the root moves the earlier
        // lines did not play, searched at full width. A line a stop cuts short
        // is not reported; its previous depth stands.
        struct ExtraLine { int score; std::vector<Move> pv; };
        std::vector<ExtraLine> extra_lines;
        // On the record, each line is the first not yet searched this
        // iteration, under its own window and following its own last line.
        // The record keeps the finished lines in order at its front.
        int finished = 1;
        for (int k = 2; k <= state_.multipv_lines && cur_best != MOVE_NONE && !state_.stopped; ++k) {
            state_.root_line = k - 1;
            const RootMove& line = state_.root_moves[static_cast<size_t>(state_.root_line)];
            state_.prev_pv_len = 0;
            if (state_.root_iterations > 0) {
                state_.prev_pv_len = std::min<int>(static_cast<int>(line.previous_pv.size()), MAX_PLY);
                std::copy_n(line.previous_pv.begin(), state_.prev_pv_len, state_.prev_pv);
            }
            state_.pv_len[0] = 0;
            state_.sel_depth = 0;
            // A move that was no line's last iteration has no previous score.
            const bool was_mate = line.previous_score != kRootScoreNone
                               && std::abs(line.previous_score) >= MATE_SCORE - MAX_PLY;
            if (depth <= KLIT(asp_min_depth) || was_mate)
                search_window(depth, -INF_SCORE, INF_SCORE, searched_depth);
            else
                search_line_window();
            if (state_.stopped || state_.pv_len[0] == 0)
                break;
            ++finished;
            std::stable_sort(state_.root_moves.begin(), state_.root_moves.begin() + finished,
                             b5::root_move_before);
        }
        state_.root_line = 0;
        if (finished > 1) {
            // Line 1 is now the best of the lines, and what the next
            // iteration reads of this one.
            const RootMove& best = state_.root_moves.front();
            prev_score = best.score;
            state_.sel_depth = best.sel_depth;
            result.seldepth = best.sel_depth;
            for (int k = 0; k < finished; ++k) {
                const RootMove& rm = state_.root_moves[static_cast<size_t>(k)];
                extra_lines.push_back({rm.score, rm.pv});
            }
        }

        // What the next iteration reads of this one: the first line's PV and
        // its raw score.
        state_.prev_pv_len = static_cast<int>(first_line.size());
        std::copy(first_line.begin(), first_line.end(), state_.prev_pv);
        state_.prev_root_score = score;

        double elapsed = elapsed_seconds();
        if (extra_lines.empty()) {
            send_info(depth, 1, reported_score, first_line, current_nodes(), elapsed);
        } else {
            // The record's lines, best first, so `bestmove` is always line 1.
            std::vector<ExtraLine> lines;
            for (ExtraLine& line : extra_lines) {
                const int tb_display = root_tablebase_display(line.pv.front());
                lines.push_back({tb_display != VALUE_NONE ? tb_display : line.score,
                                 std::move(line.pv)});
            }
            if (lines.front().pv.front() != result.bestmove) {
                result.bestmove   = lines.front().pv.front();
                result.pv         = lines.front().pv;
                result.pondermove = result.pv.size() > 1 ? result.pv[1]
                                  : ponder_from_tt(board, result.bestmove);
                result.score      = lines.front().score;
            }
            for (size_t k = 0; k < lines.size(); ++k)
                send_info(depth, static_cast<int>(k) + 1, lines[k].score, lines[k].pv,
                          current_nodes(), elapsed);
        }

        ++state_.root_iterations;

        // The answer as this iteration left it: what TmForm 1 judges now and
        // remembers for the next move.
        const bool recorded = !state_.root_moves.empty() && state_.root_moves.front().score != kRootScoreNone;
        const int  root_score   = recorded ? state_.root_moves.front().score : score;
        const int  root_average = recorded ? state_.root_moves.front().average : score;
        if (donor_clock) {
            const SearchParams& tp = limits.params;
            if (depth == start_depth || result.bestmove != first_move) {
                first_move  = result.bestmove;
                last_change = depth;
            }
            int& four_back = recent_scores[(state_.root_iterations - 1) % 4];
            settled      = root_clock::settled(depth - last_change, tp.tm_settle_from, tp.tm_settle_to);
            root_changes = root_changes / 2.0 + state_.root_best_changes;
            const double falling     = root_clock::falling(root_score, clock_memory_.last_average, four_back,
                                                           tp.tm_fall_average, tp.tm_fall_score,
                                                           tp.tm_fall_base, tp.tm_fall_most);
            const double reduction   = root_clock::reduction(clock_memory_.last_reduction, settled);
            const double instability = root_clock::instability(root_changes, tp.tm_changes);
            const double effort      = root_clock::effort(recorded ? state_.root_moves.front().effort : 0,
                                                          line_one_nodes);
            four_back            = root_score;
            state_.clock_factor  = falling * reduction * instability * effort;
            const bool   timed   = state_.soft_limit > 0.0 && !state_.pondering;
            const double total   = move_time();
            if (limits.tm_debug && shared_.info) {
                char line[256];
                std::snprintf(line, sizeof(line),
                              "info string tm iter depth=%d searched=%d score=%d average=%d elapsed_ms=%.1f falling=%.3f"
                              " reduction=%.3f instability=%.3f effort=%.3f total_ms=%.1f",
                              depth, searched_depth, root_score, root_average, elapsed * 1000.0, falling, reduction, instability,
                              effort, timed ? total * 1000.0 : 0.0);
                shared_.info(line);
            }
            if (timed && (elapsed >= total || root_clock::mate_decided(root_score)))
                stop_after_iteration = true;
            deepen = !timed || elapsed <= total * (tp.tm_deepen / 100.0);
        }
        answer_score   = root_score;
        answer_average = root_average;
        if (stop_after_iteration)
            break;

        // Adaptive soft time limit:
        // The more stable the best move, the less time we need to confirm it.
        // stability=0 → 100% of soft, stability=6+ → ~64% of soft
        // A significant score drop signals instability — extend time budget.
        // Only the main thread owns a clock. Helpers run until `shared_.stop`,
        // which the pool sets when main returns.
        if (state_.soft_limit > 0.0 && !state_.pondering && config_.thread_id == 0 && !donor_clock) {
            const SearchParams& tp = config_.limits.params;
            double stability_scale = 1.0 - (tp.tm_stability / 1000.0) * std::min(best_stability, 6);
            // Score-based time extension: if score dropped enough, take more time
            int score_drop = prev_score_saved - score;
            double score_scale = (depth > 4 && score_drop > tp.tm_scoredrop_thr)
                               ? 1.0 + std::min(score_drop - tp.tm_scoredrop_thr, 120)
                                       / static_cast<double>(tp.tm_scoredrop_div)
                               : 1.0;
            double effort_scale = (depth > 5 && state_.root_best_effort >= tp.tm_effort_hi) ? tp.tm_effort_hi_mult / 100.0
                                : (depth > 5 && state_.root_best_effort <= tp.tm_effort_lo) ? tp.tm_effort_lo_mult / 100.0
                                : 1.0;
            // Instability extension: a thrashing root best move raises the
            // threshold and buys more time, complementing stability_scale.
            double instability_scale = 1.0 + std::min(best_move_changes, 2.0) * (tp.tm_instability / 100.0);
            if (elapsed >= state_.soft_limit * stability_scale * score_scale
                         * effort_scale * instability_scale)
                break;
        }

        // Do not stop at the first forced mate. A shallow iteration can find a
        // longer checking mate before a deeper iteration sees a shorter quiet
        // mating net. Only mate-in-1 is impossible to improve.
        if (limits.mate > 0 && std::abs(score) >= MATE_SCORE - MAX_PLY) {
            const int mate_in = (MATE_SCORE - std::abs(score) + 1) / 2;
            if (mate_in > 0 && mate_in <= limits.mate)
                break;
        }
        if (score >= MATE_SCORE - 1)
            break;
    }

    if (answer_score != kRootScoreNone) {
        clock_memory_.last_score   = answer_score;
        clock_memory_.last_average = answer_average;
        if (donor_clock)
            clock_memory_.last_reduction = settled;
    }

    result = sanitize_search_result(board, result);
    // A stop can discard an iteration whose lines already named another move
    // (a long fail-high on a new move prints its bound line). The last line
    // before `bestmove` names the move played, so the result's line repeats.
    // It goes through send_info like every line, so in analysis it gets the
    // same tablebase extension; under a clock send_info extends nothing.
    if (shared_.info && config_.thread_id == 0 && result.bestmove != MOVE_NONE
        && state_.last_line_move != MOVE_NONE && state_.last_line_move != result.bestmove)
        send_info(result.depth, 1, result.score, result.pv, current_nodes(), elapsed_seconds());
    // Publish whatever this thread accumulated since the last batch boundary,
    // so the shared total is exact once the pool joins.
    flush_shared_nodes();
    // Harvest the Board-side speed counters before state_.board is dropped;
    // print_search_diag() runs after this point.
    state_.diag.see_ge_calls      = board.see_ge_call_count();
    state_.diag.gives_check_calls = board.gives_check_call_count();
#ifdef BASILISK_DIAGNOSTIC
    const auto harvest = [](const CrossColourReads& r, int64_t& reads, int64_t& other_only,
                            int64_t& mixed, int64_t& other_ppm) {
        reads = r.reads; other_only = r.other_only; mixed = r.mixed; other_ppm = r.other_share_ppm;
    };
    DiagCounters& d = state_.diag;
    harvest(hist_.shadow->reads(ShadowTable::Capture),
            d.xc_cap_reads, d.xc_cap_other_only, d.xc_cap_mixed, d.xc_cap_other_ppm);
    harvest(hist_.shadow->reads(ShadowTable::Continuation),
            d.xc_cont_reads, d.xc_cont_other_only, d.xc_cont_mixed, d.xc_cont_other_ppm);
    harvest(hist_.shadow->reads(ShadowTable::Pawn),
            d.xc_pawn_reads, d.xc_pawn_other_only, d.xc_pawn_mixed, d.xc_pawn_other_ppm);
    harvest(hist_.shadow->reads(ShadowTable::ContCorr),
            d.xc_corr_reads, d.xc_corr_other_only, d.xc_corr_mixed, d.xc_corr_other_ppm);
#endif
    state_.board = nullptr;
    shared_.pool = PoolResources{};
    state_.root_ordering = RootOrdering{};
    state_.pondering = false;
    state_.root_tb_moves.clear();
    state_.root_moves.clear();
    state_.root_line = 0;
    state_.root_iterations = 0;
    result.nodes      = state_.nodes;
    result.tbhits     = state_.tb_hits;
    result.elapsed_ms = int64_t(elapsed_seconds() * 1000.0);

    if (shared_.info && config_.limits.diag)
        print_search_diag(state_.diag, evaluator_, shared_.info);
#if defined(BASILISK_TUNE) || defined(BASILISK_DIAGNOSTIC)
    if (config_.limits.decision_trace)
        state_.trace.print(shared_.info, config_.limits.root_moves);
    state_.price.print(shared_.info);
#endif

    // TM_Debug: one line per move with the time budget, the elapsed time and
    // the go-receipt to search-start dispatch latency, on the reporting
    // thread only.
    if (shared_.info && config_.limits.tm_debug) {
        long long dispatch_ms = -1;
        if (config_.limits.go_recv_time.time_since_epoch().count() != 0)
            dispatch_ms = int64_t(std::chrono::duration<double, std::milli>(
                              state_.start_time - config_.limits.go_recv_time).count());
        shared_.info("info string tm soft_ms=" + std::to_string(int64_t(state_.soft_limit * 1000.0))
               + " hard_ms="     + std::to_string(int64_t(state_.hard_limit * 1000.0))
               + " elapsed_ms="  + std::to_string(int64_t(elapsed_seconds() * 1000.0))
               + " dispatch_ms=" + std::to_string(dispatch_ms)
               + " longest_window_start_ms=" + std::to_string(int64_t(state_.longest_window_start * 1000.0))
               + " longest_window_ms=" + std::to_string(int64_t(state_.longest_window * 1000.0)));
    }
    return result;
}

