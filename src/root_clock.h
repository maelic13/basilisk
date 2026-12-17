#pragma once

// The second form of the clock (TmForm 1): Stockfish's time manager, as pure
// functions the driver and the tests share. Times are in milliseconds and
// scores in internal units from the root mover's side. The constants that are
// not parameters are Stockfish's.
//
// The budget comes before the search: an optimum to aim at and a maximum never
// to pass. After each iteration the optimum is multiplied by four factors, each
// of which asks whether more search could still change the move.

#include "constants.h"
#include "search_root.h"
#include <algorithm>
#include <cmath>
#include <cstdint>

namespace root_clock {

// What one move's search leaves for the next one of the same game.
struct Memory {
    double control_scale  = -1.0;            // unset while negative
    int    last_average   = kRootScoreNone;  // the answer's average, unset before a search
    int    last_score     = kRootScoreNone;  // and its score
    double last_reduction = 0.85;
};

struct Scales {
    double left;     // the clock the optimum is a share of
    double optimum;  // that share
    double maximum;  // the maximum over the optimum
};

// More time a move at a longer control. Set once a game, from its first clock.
[[nodiscard]] inline double control_scale(double left) {
    return 0.3272 * std::log10(left) - 0.4141;
}

// The share kept of the optimum when the other side has more time: `behind` is
// the percent of the clocks' relative difference taken off it.
[[nodiscard]] inline double behind_scale(double own, double other, int behind) {
    return 1.0 + behind / 100.0 * std::min(0.0, (own - other) / (1.0 + own + other));
}

// The budget's scales without a move count to the next control. Under a second
// of clock the moves planned for shrink with it, which keeps a reserve: fifty
// increments that have not come yet cannot be spent.
[[nodiscard]] inline Scales sudden_death(double own, double other, double inc, double overhead,
                                         int ply, int behind, Memory& memory) {
    const int    horizon = own < 1000.0 ? static_cast<int>(own * 0.05) : 50;
    const double left    = std::max(1.0, own + inc * (horizon - 1) - overhead * (2 + horizon));
    if (memory.control_scale < 0.0)
        memory.control_scale = control_scale(left);

    const double lg        = std::log10(std::max(1.0, own) / 1000.0);
    const double opt_const = std::min(0.0029869 + 0.00033554 * lg, 0.004905);
    const double max_const = std::max(3.3744 + 3.0608 * lg, 3.1441);
    const double share     = std::min(0.012112 + std::pow(ply + 3.22713, 0.46866) * opt_const,
                                      0.19404 * own / left);
    return {left, share * memory.control_scale * behind_scale(own, other, behind),
            std::min(6.873, max_const + ply / 12.352)};
}

// A falling score buys time, a steady or rising one gives it back. `average`
// and `earlier` are the last move's average and the score four iterations ago;
// the weights are hundredths of a percent a unit, `base` the factor's start in
// hundredths of a percent and `most` its ceiling in thousandths. The first move
// of a game has nothing to compare with and gets the most.
[[nodiscard]] inline double falling(int score, int average, int earlier, int average_weight, int score_weight,
                                    int base, int most) {
    constexpr double kLeast = 0.576;
    const double     ceiling = most / 1000.0;
    if (average == kRootScoreNone)
        return ceiling;
    const double drop = average_weight / 100.0 * (average - score) + score_weight / 100.0 * (earlier - score);
    return std::clamp((base / 100.0 + drop) / 100.0, kLeast, ceiling);
}

// How settled the best move is, by the iterations since it last changed: it
// starts to save at `from` and saves the most by `to`, both in hundredths of an
// iteration.
[[nodiscard]] inline double settled(int iterations, int from, int to) {
    const double start = from / 100.0, end = to / 100.0;
    return std::clamp(0.639 + (1.712 - 0.639) * (iterations - start) / (end - start), 0.629, 1.544);
}

// Less time for a settled move. The last move's value carries over, so time
// saved on one move is partly given to the next.
[[nodiscard]] inline double reduction(double last_settled, double now_settled) {
    return (1.468 + last_settled) / (2.284 * now_settled);
}

// More time while root moves keep replacing each other. `changes` halves each
// iteration; `weight` is hundredths a change.
[[nodiscard]] inline double instability(double changes, int weight) {
    return 1.077 + weight / 100.0 * changes;
}

// Less time when most of the search went to the best move already.
[[nodiscard]] inline double effort(int64_t best_nodes, int64_t all_nodes) {
    const double share = static_cast<double>(best_nodes) / static_cast<double>(std::max<int64_t>(1, all_nodes));
    return std::clamp(0.969 + (0.714 - 0.969) * (share - 0.758) / (1.0451 - 0.758), 0.693, 0.838);
}

// When a fail high on the chosen move may end the search: past `percent` of the
// optimum, and not before the time the last iteration granted is used. That time
// is often more than twice the optimum, and a stop inside it would take back
// what the factors had just given.
[[nodiscard]] inline double fail_high_limit(double optimum, double granted, int percent) {
    return std::max(optimum * (percent / 100.0), granted);
}

// A root with one legal move needs no search, only a score to show.
inline constexpr double kOneMoveMs = 500.0;

// The depth of an iteration after `held` iterations that started past the point
// where a deeper one could finish: three plies less for every four of them.
[[nodiscard]] inline int held_depth(int depth, int held) {
    return std::max(1, depth - 3 * (held + 1) / 4);
}

// A mate too short to improve on, or to escape.
[[nodiscard]] inline bool mate_decided(int score) {
    return score >= MATE_SCORE - 3 || score == -MATE_SCORE + 2;
}

}  // namespace root_clock
