#pragma once

#include <limits>
#include <string_view>

inline constexpr std::string_view engineName    = "Basilisk";
inline constexpr std::string_view engineVersion = "1.13.0-dev";
inline constexpr std::string_view engineAuthor  = "Miloslav Macurek";

// Default search limit when "go" is sent without explicit limits.
inline constexpr int defaultMoveOverhead = 10;
inline constexpr int defaultSearchDepth  = 7;
inline constexpr int tablebaseWinScore   = 20000;   // display scale: `cp 20000 - plies`

// Score bands, from the top: mates in [MATE_SCORE - MAX_PLY, MATE_SCORE],
// tablebase results in [tablebaseValue - MAX_PLY, tablebaseValue] (a win `n`
// plies from the root is tablebaseValue - n), then evaluations below
// tablebaseWinInMaxPly. The two upper bands are decisive. Search, table and
// evaluation all read them here.
inline constexpr int MAX_PLY              = 128;
inline constexpr int MATE_SCORE           = 32000;
// Above every score: the full window's bound, and a TT entry's "no static
// evaluation"; VALUE_NONE is "no score", an evaluation-only TT entry's slot.
inline constexpr int INF_SCORE            = MATE_SCORE + 1;
inline constexpr int VALUE_NONE           = MATE_SCORE + 2;
inline constexpr int tablebaseValue       = MATE_SCORE - MAX_PLY - 1;
inline constexpr int tablebaseWinInMaxPly = tablebaseValue - MAX_PLY;

inline constexpr int infiniteDepth = std::numeric_limits<int>::max();

// The largest `Threads` value: a flat bound, since the host's core count is
// under-reported inside containers. Defined once, because the option
// advertises it and the pool enforces it.
inline constexpr int maxSearchThreads = 1024;
int max_search_threads();

inline constexpr std::string_view startPosition =
    "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
