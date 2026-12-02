#pragma once

// The clock budget for one move: the optimum the search aims at and the
// maximum it may not pass, in milliseconds. A pure function of the clock, so
// the budget can be tested without a search.

#include <algorithm>
#include <cmath>

struct ClockBudget {
    double optimum_ms = 0.0;
    double maximum_ms = 0.0;
};

// time and inc are the side to move's clock and increment, overhead the Move
// Overhead, movestogo the moves left in the period (0 for sudden death or an
// increment), game_ply the game's ply at the root. opt_mult_pct and
// max_mult_pct scale the budget (100 is a no-op); smp_reserve is extra clock
// kept back when several threads search.
[[nodiscard]] inline ClockBudget clock_budget(double time, double inc, double overhead,
                                              int movestogo, int game_ply, int opt_mult_pct,
                                              int max_mult_pct, double smp_reserve) {
    const bool   explicit_mtg = movestogo > 0;
    const double mtg = explicit_mtg ? std::min(movestogo, 50) : 50.0;

    // SF: timeLeft = max(1, time + inc*(mtg-1) - overhead*(2+mtg))
    const double time_left = std::max(1.0,
        time + inc * (mtg - 1.0) - overhead * (2.0 + mtg));

    const double ply = static_cast<double>(std::max(0, game_ply));

    double opt_scale, max_scale;
    if (explicit_mtg) {
        // The clock refills after the period's last move, so the budget is
        // the even share of what is left. A share that grows with the game's
        // ply, sudden death's hedge against a long game, takes more than the
        // even share on every move; compounded over a period it leaves the
        // last moves a small part of their share and ends each period on
        // the time-safety reserve.
        opt_scale = std::min(1.0 / mtg, 0.88 * time / time_left);
        max_scale = 1.3 + 0.11 * mtg;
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

    // Overall budget multipliers, tunable; the defaults are a no-op.
    optimum_ms *= opt_mult_pct / 100.0;
    maximum_ms *= max_mult_pct / 100.0;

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
    const double reserve      = 2.0 * overhead + smp_reserve;
    const double hard_ceiling = std::max(time - reserve, 1.0);
    maximum_ms = std::min(maximum_ms, hard_ceiling);
    optimum_ms = std::min(optimum_ms, maximum_ms);

    return {optimum_ms, maximum_ms};
}
