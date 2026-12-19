#pragma once

// The root record's and the aspiration window's arithmetic, as pure functions
// the driver, the kernel and the tests share.

#include "constants.h"
#include "kernel_literals.h"
#include "search_root.h"
#include <algorithm>
#include <cstdint>

namespace b5 {

// One root search's weights in the running average and mean square, in 32nds:
// the more of the move's nodes this search took, the more it counts.
struct EmaWeights {
    int average;
    int mean_sq;
};

[[nodiscard]] inline EmaWeights ema_weights(int64_t nodes, int64_t earlier) {
    const int64_t e = std::max<int64_t>(earlier, 1);
    const int w = static_cast<int>(std::clamp<int64_t>(32 * nodes * 2 / (nodes * 2 + KLIT(ema_chi) * e),
                                                         KLIT(ema_min), KLIT(ema_max)));
    return {w, std::min(w, KLIT(ema_msq_max))};
}

[[nodiscard]] inline int blend_average(int average, int value, int weight) {
    if (average == kRootScoreNone)
        return value;
    return (value * weight + average * (32 - weight)) / 32;
}

[[nodiscard]] inline int64_t blend_mean_sq(int64_t mean_sq, int value, int weight) {
    const int64_t square = int64_t(value) * (value < 0 ? -value : value);
    if (mean_sq == kRootMeanSqNone)
        return square;
    return (square * weight + mean_sq * (32 - weight)) / 32;
}

// The largest width the window arithmetic carries: past twice the score range
// every window is open already.
inline constexpr int kMaxWindowDelta = 2 * INF_SCORE;

// A root window's width, in thousandths of a unit. In whole units a width
// under three would never grow, and the loop would cycle for ever between two
// bounds.
inline constexpr int64_t kMaxWindowWidth = int64_t(1000) * kMaxWindowDelta;

// The first width: the base, the thread's offset, and the mean square of the
// line's scores over its divisor, so a stable level score searches narrowly and a
// won one is open from its first search.
[[nodiscard]] inline int64_t first_width(int base, int thread_id, int64_t mean_sq, int msq_div) {
    const int64_t magnitude = mean_sq < 0 ? -mean_sq : mean_sq;
    return std::min<int64_t>(base + (thread_id % 8) * 282 + magnitude * 1000 / msq_div, kMaxWindowWidth);
}

[[nodiscard]] inline int64_t grow_width(int64_t width, int growth) {
    return std::min<int64_t>(width + growth * width / 128, kMaxWindowWidth);
}

// The bound's distance in whole units, rounded up: on integer scores the open
// interval (average - width, average + width) exactly.
[[nodiscard]] inline int width_delta(int64_t width) {
    return static_cast<int>((width + 999) / 1000);
}

struct RootWindow {
    int alpha;
    int beta;
};

[[nodiscard]] inline RootWindow first_window(int average, int delta) {
    return {std::max(average - delta, -INF_SCORE), std::min(average + delta, INF_SCORE)};
}

// A fail low: the bound just proved is the new top, and alpha moves below the score.
[[nodiscard]] inline RootWindow after_fail_low(RootWindow window, int score, int delta) {
    return {std::max(score - delta, -INF_SCORE), window.alpha};
}

// A fail high: alpha follows the old top, kept within the width, and beta moves
// above the score.
[[nodiscard]] inline RootWindow after_fail_high(RootWindow window, int score, int delta) {
    return {std::max(window.beta - delta, window.alpha), std::min(score + delta, INF_SCORE)};
}

// LMR's share of the node's window against the root's. A null window counts
// 0.282 of a unit, so that it stays small beside a narrow root window; the
// node's type tells them apart, since a PV window can narrow to one unit too.
[[nodiscard]] inline int lmr_window_term(bool pv, int delta, int root_delta) {
    return (pv ? delta * KLIT(lmr_window_pv) : KLIT(lmr_window_null)) / root_delta;
}

// How far past the full depth a reduced search may go: two plies while the line
// holds no extension from a negative reduction yet, otherwise the full depth.
[[nodiscard]] inline int negext_ceiling(int new_depth, int path) {
    return new_depth + (path < 1 ? 2 : 0);
}

// A later iteration lost a mate that an earlier one proved. `last` is the best
// line's score over the search so far.
[[nodiscard]] inline bool forgotten_mate(int last, int score) {
    const auto magnitude = [](int value) { return value < 0 ? -value : value; };
    return last != kRootScoreNone && magnitude(last) >= MATE_SCORE - MAX_PLY && magnitude(score) < magnitude(last);
}

// The record's order: by score, then by the last iteration's score. Every move
// but the line's best holds the "none" score, so a stable sort keeps the rest in
// the order they had.
[[nodiscard]] inline bool root_move_before(const RootMove& a, const RootMove& b) {
    return a.score != b.score ? a.score > b.score : a.previous_score > b.previous_score;
}

}  // namespace b5
