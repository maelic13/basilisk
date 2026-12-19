#pragma once

#include "run_control.h"

// bench [depth] [repeats] [threads]: searches the fixed 40 positions and
// prints the fingerprint, branching factors and, over several repeats, the
// best speed. `control` stops the run between or inside searches; a stopped
// run says so and prints no summary.
void run_bench(int depth = 13, int repeats = 1, int threads = 1,
               const RunControl& control = RunControl{});

// The 40-position suite, exposed for the packaged-FEN legality sweep:
// every FEN the repo ships must parse under STRICT validation.
#include <array>
#include <string_view>
const std::array<std::string_view, 40>& bench_fens();
