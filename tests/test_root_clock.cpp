/// The second form of the clock (TmForm 1): its formulas against values worked
/// out by hand, and its rules through whole searches, read from the TM_Debug
/// lines so that no check depends on how fast the machine is.

#include "bitboard.h"
#include "board.h"
#include "eval.h"
#include "parameters.h"
#include "root_clock.h"
#include "search_root.h"
#include "search_worker.h"
#include "test_harness.h"
#include "tt.h"
#include "zobrist.h"

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <memory>
#include <string>
#include <thread>
#include <utility>
#include <vector>

static constexpr const char* kStart = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
// White's king has one move, g1: every other square is held by the rook or the king.
static constexpr const char* kOneMove = "8/8/8/8/8/6k1/r7/7K w - - 0 1";

static bool near(double value, double expected, double tolerance = 1e-4) {
    return std::abs(value - expected) <= tolerance;
}

struct Iteration {
    double depth, searched, score, average, elapsed, falling, reduction, instability, effort, total;
};

struct Run {
    SearchResult result;
    int soft = -1, hard = -1;
    std::vector<Iteration> iterations;
};

static double field(const std::string& line, const std::string& name) {
    const auto at = line.find(" " + name + "=");
    return at == std::string::npos ? NAN : std::strtod(line.c_str() + at + name.size() + 2, nullptr);
}

/// One engine thread playing the moves of one game.
struct Player {
    TranspositionTable tt{4};
    std::atomic_bool stop{false}, ponderhit{false};
    Run run;
    std::unique_ptr<Searcher> searcher = std::make_unique<Searcher>(
        tt, stop, [this](const std::string& line) { read(line); }, &ponderhit);

    void read(const std::string& line) {
        if (line.rfind("info string tm iter", 0) == 0)
            run.iterations.push_back({field(line, "depth"), field(line, "searched"), field(line, "score"),
                                      field(line, "average"), field(line, "elapsed_ms"), field(line, "falling"),
                                      field(line, "reduction"), field(line, "instability"),
                                      field(line, "effort"), field(line, "total_ms")});
        else if (line.rfind("info string tm soft_ms", 0) == 0) {
            run.soft = static_cast<int>(std::lround(field(line, "soft_ms")));
            run.hard = static_cast<int>(std::lround(field(line, "hard_ms")));
        }
    }

    Run play(const SearchLimits& limits, const char* fen = kStart) {
        run = Run{};
        Board board;
        board.set_fen(fen);
        run.result = searcher->search(board, limits);
        return run;
    }
};

// Stockfish's constants, for which the numbers here are worked out, whatever
// the engine's own are.
static SearchParams reference_constants() {
    SearchParams params;
    params.tm_opt_mult     = 100;
    params.tm_max_mult     = 100;
    params.tm_fall_average = 511;
    params.tm_fall_score   = 244;
    params.tm_fall_base    = 1148;
    params.tm_fall_most    = 1728;
    params.tm_settle_from  = 496;
    params.tm_settle_to    = 1879;
    params.tm_changes      = 223;
    params.tm_behind       = 90;
    params.tm_deepen       = 50;
    return params;
}

static SearchLimits clock_limits(int white, int black, int increment, int depth = 4) {
    SearchLimits limits;
    limits.params = reference_constants();
    limits.clock = true;
    limits.wtime = white;
    limits.btime = black;
    limits.winc = limits.binc = increment;
    limits.overhead = 10;
    limits.tm_debug = true;
    limits.depth = depth;
    return limits;
}

static Run one(const SearchLimits& limits, const char* fen = kStart) {
    Player player;
    return player.play(limits, fen);
}

// ---- The formulas -----------------------------------------------------------

static void test_budget_formula() {
    struct Row { double own, other, inc; int ply; double left, optimum, maximum; };
    // left, the optimum's share and the maximum's multiple, from the formulas
    // worked out separately; 999 and 1000 stand either side of the horizon's bend.
    const Row rows[] = {
        {3000, 3000, 30, 0, 3950, 0.013394, 4.834773},
        {3000, 3000, 30, 40, 3950, 0.023262, 6.873},
        {1500, 3000, 30, 40, 2450, 0.014549, 6.873},
        {500, 500, 30, 120, 950, 0.022219, 6.873},
        {999, 999, 30, 120, 1929, 0.026847, 6.873},
        {1000, 1000, 30, 120, 1950, 0.026910, 6.873},
        {180000, 180000, 2000, 60, 277480, 0.052288, 6.873},
    };
    begin_section("budget: left, share and multiple by hand");
    for (const Row& row : rows) {
        root_clock::Memory memory;
        const auto scales = root_clock::sudden_death(row.own, row.other, row.inc, 10, row.ply, 90, memory);
        EXPECT(near(scales.left, row.left));
        EXPECT(near(scales.optimum, row.optimum, 2e-6));
        EXPECT(near(scales.maximum, row.maximum, 2e-6));
    }
    end_section();

    begin_section("budget: an empty clock stays finite");
    for (double own : {0.0, 1.0, 5.0, 19.0}) {
        root_clock::Memory memory;
        const auto scales = root_clock::sudden_death(own, 0, 0, 10, 10, 90, memory);
        EXPECT(std::isfinite(scales.optimum) && std::isfinite(scales.maximum));
        EXPECT(scales.left >= 1.0);
    }
    end_section();

    begin_section("behind on the clock: cut, never a bonus");
    EXPECT(near(root_clock::behind_scale(1500, 3000, 90), 0.700067));
    EXPECT_EQ(root_clock::behind_scale(3000, 1500, 90), 1.0);
    EXPECT_EQ(root_clock::behind_scale(3000, 3000, 90), 1.0);
    EXPECT_EQ(root_clock::behind_scale(3000, 0, 90), 1.0);
    EXPECT_EQ(root_clock::behind_scale(1500, 3000, 0), 1.0);
    end_section();
}

// The falling factor at Stockfish's base and ceiling.
static double falling_at_seeds(int score, int average, int earlier, int average_weight, int score_weight) {
    return root_clock::falling(score, average, earlier, average_weight, score_weight, 1148, 1728);
}

// The two factors as they were written with their constants as literals: at the
// seeds the parameters must give these to the last bit.
static double literal_falling(int score, int average, int earlier, int average_weight, int score_weight) {
    if (average == kRootScoreNone)
        return 1.728;
    const double drop = average_weight / 100.0 * (average - score) + score_weight / 100.0 * (earlier - score);
    return std::clamp((11.48 + drop) / 100.0, 0.576, 1.728);
}

static double literal_settled(int iterations) {
    return std::clamp(0.639 + (1.712 - 0.639) * (iterations - 4.96) / (18.79 - 4.96), 0.629, 1.544);
}

static void test_factors() {
    begin_section("falling score: floor, slope, ceiling, first move");
    EXPECT(near(falling_at_seeds(20, 20, 20, 511, 244), 0.576));
    // Ten units under both: 0.1148 + 10 * (5.11 + 2.44) / 100.
    EXPECT(near(falling_at_seeds(10, 20, 20, 511, 244), 0.8698));
    // Only the average, then only the earlier score.
    EXPECT(near(falling_at_seeds(10, 30, 10, 511, 244), 1.1368));
    EXPECT(near(falling_at_seeds(10, 10, 40, 511, 244), 0.8468));
    EXPECT(near(falling_at_seeds(-500, 20, 20, 511, 244), 1.728));
    EXPECT(near(falling_at_seeds(500, 20, 20, 511, 244), 0.576));
    EXPECT(near(falling_at_seeds(0, kRootScoreNone, 0, 511, 244), 1.728));
    end_section();

    begin_section("settled move: clamps, and time carried over");
    EXPECT(near(root_clock::settled(0, 496, 1879), 0.629));
    EXPECT(near(root_clock::settled(10, 496, 1879), 1.030027, 1e-5));
    EXPECT(near(root_clock::settled(40, 496, 1879), 1.544));
    EXPECT(near(root_clock::reduction(1.544, 1.544), 0.854115, 1e-5));
    EXPECT(near(root_clock::reduction(0.85, 0.629), 1.613491, 1e-5));
    end_section();

    begin_section("changes and effort");
    EXPECT(near(root_clock::instability(0, 223), 1.077));
    EXPECT(near(root_clock::instability(1.5, 223), 4.422));
    EXPECT(near(root_clock::effort(100, 1000), 0.838));
    EXPECT(near(root_clock::effort(1000, 1000), 0.754057, 1e-5));
    EXPECT(near(root_clock::effort(0, 0), 0.838));
    end_section();

    begin_section("the four opened constants: the literals' values exactly at the seeds");
    // Bit for bit, over drops through the floor, the band and the ceiling, both
    // weights, the first move, and every settled count from a fresh move to
    // past the top.
    for (int score = -400; score <= 400; score += 7)
        for (int average : {-300, -40, 0, 13, 250, kRootScoreNone})
            for (int earlier : {-200, 0, 31, 180})
                for (auto [wa, ws] : {std::pair{511, 244}, std::pair{0, 0}, std::pair{1500, 800}})
                    EXPECT_EQ(falling_at_seeds(score, average, earlier, wa, ws),
                              literal_falling(score, average, earlier, wa, ws));
    for (int iterations = -2; iterations <= 40; ++iterations) {
        EXPECT_EQ(root_clock::settled(iterations, 496, 1879), literal_settled(iterations));
        for (double last : {0.629, 0.85, 1.2, 1.544})
            EXPECT_EQ(root_clock::reduction(last, root_clock::settled(iterations, 496, 1879)),
                      root_clock::reduction(last, literal_settled(iterations)));
    }
    end_section();

    begin_section("TmFallBase: where the factor leaves its floor");
    // One weight of one unit a point, so the drop is the average less the score.
    const auto base_at = [](int base, int drop) { return root_clock::falling(0, drop, 0, 100, 0, base, 1728); };
    // A drop of 90 inside the band: (base / 100 + 90) / 100.
    EXPECT(near(base_at(-2000, 90), 0.70, 1e-12));
    EXPECT(near(base_at(0, 90), 0.90, 1e-12));
    EXPECT(near(base_at(3000, 90), 1.20, 1e-12));
    // The floor, 0.576, holds until the drop passes 57.6 less base / 100.
    for (auto [base, last_on_floor] : {std::pair{-2000, 77}, std::pair{0, 57}, std::pair{3000, 27}}) {
        EXPECT_EQ(base_at(base, last_on_floor), 0.576);
        EXPECT(base_at(base, last_on_floor + 1) > 0.576);
        EXPECT(near(base_at(base, last_on_floor + 1), (base / 100.0 + last_on_floor + 1) / 100.0, 1e-12));
    }
    end_section();

    begin_section("TmFallMost: the ceiling, and the first move's factor");
    for (int most : {1000, 2500}) {
        EXPECT_EQ(root_clock::falling(-500, 20, 20, 511, 244, 1148, most), most / 1000.0);
        EXPECT_EQ(root_clock::falling(0, kRootScoreNone, 0, 511, 244, 1148, most), most / 1000.0);
    }
    // Below the ceiling the factor does not depend on it.
    EXPECT_EQ(root_clock::falling(10, 20, 20, 511, 244, 1148, 2500), falling_at_seeds(10, 20, 20, 511, 244));
    end_section();

    begin_section("TmSettleFrom and TmSettleTo: the line between them");
    // 0.639 at `from`; 1.544, the upper limit, from from + 0.8434 (to - from) on.
    EXPECT(near(root_clock::settled(4, 400, 1400), 0.639, 1e-12));
    EXPECT(near(root_clock::settled(9, 400, 1400), 0.639 + 1.073 * 0.5, 1e-12));
    EXPECT(near(root_clock::settled(12, 400, 1400), 0.639 + 1.073 * 0.8, 1e-12));
    EXPECT_EQ(root_clock::settled(13, 400, 1400), 1.544);
    EXPECT(near(root_clock::settled(2, 200, 1000), 0.639, 1e-12));
    EXPECT(near(root_clock::settled(5, 200, 1000), 0.639 + 1.073 * 0.375, 1e-12));
    EXPECT(near(root_clock::settled(8, 200, 1000), 0.639 + 1.073 * 0.75, 1e-12));
    EXPECT_EQ(root_clock::settled(9, 200, 1000), 1.544);
    // A move that has just changed is below the line's start: the lower limit.
    EXPECT_EQ(root_clock::settled(0, 400, 1400), 0.629);
    end_section();

#ifdef BASILISK_TUNE
    begin_section("tune build: the opened constants are options, clamped to their ranges");
    const std::string options = Parameters::uci_options();
    for (const char* line : {"option name TmFallBase type spin default 2165 min -4000 max 5000",
                             "option name TmFallMost type spin default 1726 min 1000 max 3000",
                             "option name TmSettleFrom type spin default 496 min 0 max 800",
                             "option name TmSettleTo type spin default 1884 min 900 max 2900",
                             "option name TmFallAverage type spin default 308 min 0 max 1500",
                             "option name TmFallScore type spin default 144 min 0 max 800",
                             "option name TmOptMult type spin default 113 min 50 max 200",
                             "option name TmChanges type spin default 204 min 50 max 500",
                             "option name TmBehind type spin default 91 min 0 max 100",
                             "option name TmDeepen type spin default 49 min 20 max 100"})
        EXPECT(options.find(line) != std::string::npos);
    Parameters params;
    params.set_option("name TmFallBase value -9000");
    params.set_option("name TmFallMost value 9000");
    params.set_option("name TmSettleFrom value -5");
    params.set_option("name TmSettleTo value 100");
    params.set_option("name TmFallAverage value -1");
    params.set_option("name TmFallScore value -1");
    EXPECT_EQ(params.search_params.tm_fall_base, -4000);
    EXPECT_EQ(params.search_params.tm_fall_most, 3000);
    EXPECT_EQ(params.search_params.tm_settle_from, 0);
    EXPECT_EQ(params.search_params.tm_settle_to, 900);
    EXPECT_EQ(params.search_params.tm_fall_average, 0);
    EXPECT_EQ(params.search_params.tm_fall_score, 0);
    end_section();
#endif

    begin_section("held iterations: three plies in four");
    const int depths[] = {20, 19, 18, 17, 17, 16};
    for (int held = 0; held < 6; ++held)
        EXPECT_EQ(root_clock::held_depth(20, held), depths[held]);
    EXPECT_EQ(root_clock::held_depth(1, 9), 1);
    end_section();

    begin_section("fail high: not inside the time granted");
    EXPECT(near(root_clock::fail_high_limit(0.1, 0.05, 200), 0.2));
    EXPECT(near(root_clock::fail_high_limit(0.1, 0.35, 200), 0.35));
    EXPECT(near(root_clock::fail_high_limit(0.1, 0.0, 100), 0.1));
    end_section();

    begin_section("mates too short to change");
    EXPECT(root_clock::mate_decided(MATE_SCORE - 1) && root_clock::mate_decided(MATE_SCORE - 3));
    EXPECT(!root_clock::mate_decided(MATE_SCORE - 5));
    EXPECT(root_clock::mate_decided(-MATE_SCORE + 2));
    EXPECT(!root_clock::mate_decided(-MATE_SCORE + 4) && !root_clock::mate_decided(0));
    end_section();
}

// ---- The engine's budget ----------------------------------------------------

static void test_engine_budget() {
    begin_section("engine: the budget, whole milliseconds");
    Run run = one(clock_limits(3000, 3000, 30));
    EXPECT_EQ(run.soft, 52);
    EXPECT_EQ(run.hard, 255);
    run = one(clock_limits(500, 500, 30), "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 61");
    EXPECT_EQ(run.soft, 21);
    EXPECT_EQ(run.hard, 145);
    end_section();

    begin_section("engine: the side to move reads its own clock");
    const char* black = "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1";
    const Run behind = one(clock_limits(3000, 1500, 30), black);
    const Run level  = one(clock_limits(1500, 1500, 30), black);
    const Run ahead  = one(clock_limits(700, 1500, 30), black);
    EXPECT(behind.soft < level.soft);
    EXPECT(std::abs(behind.soft - 0.700067 * level.soft) <= 1.0);
    EXPECT_EQ(ahead.soft, level.soft);
    // A `go` that names one clock has no opponent's to be behind.
    EXPECT_EQ(one(clock_limits(0, 1500, 30), black).soft, level.soft);
    end_section();

    begin_section("engine: the control's scale is set once a game");
    Player player;
    const char* later = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 21";
    EXPECT_EQ(player.play(clock_limits(3000, 3000, 30)).soft, 52);
    EXPECT_EQ(player.play(clock_limits(1500, 1500, 30), later).soft, 55);
    player.searcher->clear();
    EXPECT_EQ(player.play(clock_limits(1500, 1500, 30), later).soft, 50);
    end_section();

    begin_section("engine: pondering allowed adds a quarter");
    SearchLimits limits = clock_limits(180000, 180000, 2000);
    const int plain = one(limits).soft;
    limits.ponder_option = true;
    EXPECT(std::abs(one(limits).soft - 1.25 * plain) <= 2.0);
    end_section();

    begin_section("engine: moves to the control keep their budget");
    SearchLimits cyclic = clock_limits(5000, 10000, 0);
    cyclic.movestogo = 10;
    const Run donor = one(cyclic);
    cyclic.params.tm_form = 0;
    const Run head = one(cyclic);
    EXPECT_EQ(donor.soft, head.soft);
    EXPECT_EQ(donor.hard, head.hard);
    EXPECT(donor.soft > 0);
    end_section();

    begin_section("engine: the defaults are the second form and its tuned constants");
    EXPECT_EQ(SearchParams{}.tm_form, 1);
    SearchLimits own = clock_limits(3000, 3000, 30);
    own.params = SearchParams{};
    // 1.13 times the 52.9 ms above; the maximum is of the optimum before that.
    run = one(own);
    EXPECT_EQ(run.soft, 59);
    EXPECT_EQ(run.hard, 255);
    EXPECT(!run.iterations.empty());
    SearchLimits first = clock_limits(3000, 3000, 30);
    first.params.tm_form = 0;
    run = one(first);
    EXPECT_EQ(run.soft, 69);
    EXPECT(run.iterations.empty());
    end_section();
}

// ---- The engine's rules -----------------------------------------------------

static void test_engine_rules() {
    // A ten-hour clock, so that the depth ends every search here.
    const SearchLimits slow = clock_limits(36000000, 36000000, 0, 9);

    begin_section("engine: the move's time is the optimum times the factors");
    Player player;
    Run run = player.play(slow);
    EXPECT_EQ(static_cast<int>(run.iterations.size()), 9);
    for (const Iteration& it : run.iterations) {
        const double expected = run.soft * it.falling * it.reduction * it.instability * it.effort;
        EXPECT(std::abs(it.total - std::min(expected, double(run.hard))) <= 0.005 * expected + 2.0);
        EXPECT_EQ(it.searched, it.depth);
    }
    end_section();

    begin_section("engine: the last move's average is remembered");
    EXPECT(near(run.iterations.back().falling, 1.728, 1e-3));
    const Run before = run;
    run = player.play(slow);
    const int average = static_cast<int>(before.iterations.back().average);
    for (size_t i = 0; i < run.iterations.size(); ++i) {
        const double earlier = i < 4 ? before.iterations.back().score : run.iterations[i - 4].score;
        EXPECT(near(run.iterations[i].falling,
                    falling_at_seeds(static_cast<int>(run.iterations[i].score), average,
                                     static_cast<int>(earlier), 511, 244), 6e-4));
    }
    // So is how settled its best move was: the first iteration's is 0.629.
    const double last_settled = (1.468 + 0.85) / (2.284 * before.iterations.back().reduction);
    EXPECT(near(run.iterations.front().reduction, root_clock::reduction(last_settled, 0.629), 2e-3));
    player.searcher->clear();
    EXPECT(near(player.play(slow).iterations.back().falling, 1.728, 1e-3));
    end_section();

    begin_section("engine: the score is judged against four iterations ago");
    // The move before was a knight up, so against its average the score fell by
    // enough to hold the factor off its floor, where every comparison agrees.
    const char* knight_up = "rnbqkb1r/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
    SearchLimits light = slow;
    light.params.tm_fall_average = 25;
    light.params.tm_fall_score = 100;
    Player judge;
    const Iteration last = judge.play(light, knight_up).iterations.back();
    judge.tt.clear(1);
    const std::vector<Iteration> its = judge.play(light).iterations;
    int telling = 0;
    for (size_t i = 0; i < its.size(); ++i) {
        const auto factor = [&](double earlier) {
            return falling_at_seeds(static_cast<int>(its[i].score), static_cast<int>(last.average),
                                    static_cast<int>(earlier), 25, 100);
        };
        const double expected = factor(i < 4 ? last.score : its[i - 4].score);
        EXPECT(near(its[i].falling, expected, 6e-4));
        telling += i > 0 && std::abs(expected - factor(its[i - 1].score)) > 0.01;
    }
    EXPECT(telling > 0);
    end_section();

    begin_section("engine: one legal move is capped, one searchmoves is not");
    const Run forced = one(slow, kOneMove);
    EXPECT(forced.iterations.back().total <= 500.0);
    // Nothing can replace an only move; the first iterations elsewhere do change.
    for (const Iteration& it : forced.iterations)
        EXPECT(near(it.instability, 1.077, 6e-4));
    EXPECT(before.iterations.front().instability > 1.1);
    SearchLimits chosen = slow;
    Board board;
    board.set_fen(kStart);
    chosen.root_moves = {first_legal_move(board)};
    EXPECT(one(chosen).iterations.back().total > 5000.0);
    end_section();

    begin_section("engine: a mate in two ends the search");
    const char* mate_in_two = "7k/8/4K3/8/8/8/8/6Q1 w - - 0 1";
    SearchLimits deep = clock_limits(36000000, 36000000, 0, 24);
    const Run mated = one(deep, mate_in_two);
    EXPECT_EQ(mated.result.score, MATE_SCORE - 3);
    EXPECT(mated.result.depth < 24);
    deep.params.tm_form = 0;
    EXPECT_EQ(one(deep, mate_in_two).result.depth, 24);
    end_section();

    begin_section("engine: a late iteration goes no deeper");
    // The iteration that passes 20% of the move's time is late, and the search
    // goes on to the whole of it, so at least one more follows.
    SearchLimits quick = clock_limits(20000, 20000, 0, MAX_SEARCH_DEPTH);
    quick.params.tm_deepen = 20;
    run = one(quick);
    bool was_late = false;
    int  held = 0;
    for (const Iteration& it : run.iterations) {
        if (was_late) {
            EXPECT(it.searched < it.depth);
            ++held;
        } else {
            EXPECT_EQ(it.searched, it.depth);
        }
        was_late = was_late || it.elapsed > 0.2 * it.total;
    }
    EXPECT(held > 0);
    end_section();

    begin_section("engine: searches without a clock are the same");
    for (int kind = 0; kind < 2; ++kind) {
        SearchLimits bare;
        if (kind == 0)
            bare.depth = 10;
        else
            bare.nodes = 60000;
        Player first, second;
        first.play(slow), second.play(slow);  // both remember a move
        first.tt.clear(1), second.tt.clear(1);
        bare.tm_debug = true;
        bare.params.tm_form = 0;
        const Run a = first.play(bare);
        bare.params.tm_form = 1;
        const Run b = second.play(bare);
        EXPECT_EQ(a.result.nodes, b.result.nodes);
        EXPECT_EQ(a.result.score, b.result.score);
        EXPECT(b.iterations.empty());
    }
    end_section();
}

static void test_ponderhit_keeps_the_factors() {
    begin_section("ponderhit: the move's time, not the optimum, decides");
    // The optimum is about 430 ms and the hit comes at 600. A first move's
    // factors are high, so the search has time left unless the bare optimum
    // is what ends it.
    Player player;
    SearchLimits limits = clock_limits(30000, 30000, 0, MAX_SEARCH_DEPTH);
    limits.ponder = true;
    std::thread hit([&] {
        std::this_thread::sleep_for(std::chrono::milliseconds(600));
        player.ponderhit.store(true, std::memory_order_release);
    });
    const Run run = player.play(limits);
    hit.join();
    const Iteration& last = run.iterations.back();
    const double total = run.soft * last.falling * last.reduction * last.instability * last.effort;
    EXPECT(run.soft > 300 && run.soft < 600);
    EXPECT(static_cast<double>(run.result.elapsed_ms) + 2.0
           >= std::min(total, static_cast<double>(run.hard)));
    end_section();
}

static void test_ponderhit() {
    using namespace std::chrono;
    begin_section("ponderhit: time already used ends the search");
    Player player;
    SearchLimits limits = clock_limits(2000, 2000, 0, MAX_SEARCH_DEPTH);
    limits.ponder = true;
    const auto began = steady_clock::now();
    std::thread hit([&] {
        std::this_thread::sleep_for(milliseconds(600));
        player.ponderhit.store(true, std::memory_order_release);
    });
    std::thread watchdog([&] {
        for (int i = 0; i < 1000 && player.run.soft < 0; ++i)
            std::this_thread::sleep_for(milliseconds(10));
        player.stop.store(true);
    });
    const Run run = player.play(limits);
    const auto took = duration_cast<milliseconds>(steady_clock::now() - began).count();
    hit.join();
    watchdog.join();
    EXPECT(took >= 600);
    EXPECT(took < 3000);
    EXPECT(run.soft > 0);
    EXPECT(!run.iterations.empty());
    for (const Iteration& it : run.iterations)
        EXPECT_EQ(it.searched, it.depth);
    end_section();
}

int main() {
    init_bitboards();
    init_attacks();
    Zobrist::init();
    init_eval_tables();

    std::printf("Root clock\n");
    std::printf("==========\n");

    test_budget_formula();
    test_factors();
    test_engine_budget();
    test_engine_rules();
    test_ponderhit();
    test_ponderhit_keeps_the_factors();
    return harness_summary();
}
