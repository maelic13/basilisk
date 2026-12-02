// The clock budget: sudden death and increments keep their exact budget, and
// under movestogo the budget is the even share of the clock left.

#include "time_budget.h"
#include "test_harness.h"

#include <algorithm>
#include <cmath>

namespace {

// The budget as it was before the even share, the reference for every
// control without movestogo and for the drain the even share removes.
ClockBudget reference_budget(double time, double inc, double overhead, int movestogo,
                             int game_ply, int opt_mult_pct, int max_mult_pct,
                             double smp_reserve) {
    const bool   explicit_mtg = movestogo > 0;
    const double mtg = explicit_mtg ? std::min(movestogo, 50) : 50.0;
    const double time_left = std::max(1.0,
        time + inc * (mtg - 1.0) - overhead * (2.0 + mtg));
    const double ply = static_cast<double>(std::max(0, game_ply));
    double opt_scale, max_scale;
    if (explicit_mtg) {
        opt_scale = std::min((0.88 + ply / 116.4) / mtg, 0.88 * time / time_left);
        max_scale = 1.3 + 0.11 * mtg;
    } else {
        const double log_t     = std::log10(std::max(time_left / 1000.0, 1e-9));
        const double opt_const = std::min(0.0029869 + 0.00033554 * log_t, 0.004905);
        const double max_const = std::max(3.3744 + 3.0608 * log_t, 3.1441);
        opt_scale = std::min(0.012112 + std::pow(std::max(ply + 3.22713, 0.0), 0.46866) * opt_const,
                             0.19404 * time / time_left);
        max_scale = std::min(6.873, max_const + ply / 12.352);
    }
    double optimum_ms = std::max(opt_scale * time_left, 1.0);
    double maximum_ms = std::max(
        std::min(0.8097 * time - overhead, max_scale * optimum_ms), optimum_ms);
    optimum_ms *= opt_mult_pct / 100.0;
    maximum_ms *= max_mult_pct / 100.0;
    const double hard_ceiling = std::max(time - (2.0 * overhead + smp_reserve), 1.0);
    maximum_ms = std::min(maximum_ms, hard_ceiling);
    optimum_ms = std::min(optimum_ms, maximum_ms);
    return {optimum_ms, maximum_ms};
}

// Plays one period of `moves` moves from `period_ms`, each move spending
// exactly its optimum, and returns the clock before the period's last move.
double clock_before_last_move(double period_ms, int moves, int first_ply, bool reference) {
    double clock = period_ms;
    for (int k = 0; k < moves - 1; ++k) {
        const int    mtg  = moves - k;
        const int    ply  = first_ply + 2 * k;
        const auto   b    = reference ? reference_budget(clock, 0, 10, mtg, ply, 100, 100, 0)
                                      : clock_budget(clock, 0, 10, mtg, ply, 100, 100, 0);
        clock -= b.optimum_ms;
    }
    return clock;
}

}  // namespace

int main() {
    begin_section("sudden death and increments: the budget is unchanged, bit for bit");
    {
        const double times[] = {0, 1, 5, 25, 50, 100, 300, 1000, 3000, 10000, 60000, 900000};
        const double incs[]  = {0, 10, 30, 100, 1000};
        const int    plies[] = {0, 1, 13, 40, 80, 160, 300};
        const double resv[]  = {0, 30};
        const int    mults[] = {50, 100, 200};
        int mismatches = 0;
        for (double t : times)
            for (double i : incs)
                for (int p : plies)
                    for (double r : resv)
                        for (int m : mults) {
                            const auto a = clock_budget(t, i, 10, 0, p, m, m, r);
                            const auto b = reference_budget(t, i, 10, 0, p, m, m, r);
                            if (a.optimum_ms != b.optimum_ms || a.maximum_ms != b.maximum_ms)
                                ++mismatches;
                        }
        EXPECT_EQ(mismatches, 0);
    }
    end_section();

    begin_section("movestogo: the optimum is the even share and does not grow with the ply");
    {
        const double time_left = 10000.0 - 10.0 * (2 + 40);
        for (int ply : {0, 13, 60, 120, 240}) {
            const auto b = clock_budget(10000, 0, 10, 40, ply, 100, 100, 0);
            EXPECT(std::abs(b.optimum_ms - time_left / 40.0) < 1e-9);
        }
        // movestogo above 50 is read as 50, as before.
        const auto far = clock_budget(10000, 0, 10, 80, 60, 100, 100, 0);
        EXPECT(std::abs(far.optimum_ms - (10000.0 - 10.0 * 52) / 50.0) < 1e-9);
    }
    end_section();

    begin_section("movestogo: a period spent at the optimum keeps its last move's share");
    {
        // 40/10 and 40/1 from the middle game's ply: spending the optimum on
        // every move leaves the 40th move at least the period's even share.
        EXPECT(clock_before_last_move(10000, 40, 30, false) >= 10000.0 / 40);
        EXPECT(clock_before_last_move(1000, 40, 30, false) >= 1000.0 / 40);
        EXPECT(clock_before_last_move(900000, 40, 30, false) >= 900000.0 / 40);
        // The share that grows with the ply did not: the instrument fails the
        // drain it is here to catch.
        EXPECT(clock_before_last_move(10000, 40, 30, true) < 10000.0 / 40 / 2);
    }
    end_section();

    begin_section("movestogo: the last move of a period stays inside the reserve");
    {
        for (double t : {5.0, 30.0, 100.0, 1000.0, 10000.0}) {
            const auto b = clock_budget(t, 0, 10, 1, 90, 100, 100, 0);
            EXPECT(b.optimum_ms <= b.maximum_ms);
            EXPECT(b.maximum_ms <= std::max(t - 20.0, 1.0));
            EXPECT(b.optimum_ms >= 1.0);
        }
    }
    end_section();

    return harness_summary();
}
