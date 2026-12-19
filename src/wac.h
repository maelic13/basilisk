#pragma once

// Win At Chess: 300 public tactical positions (src/wac_epd.h). `wac [depth]`
// searches each from a clean state and reports how many found an accepted best
// move. Deterministic.
// A sudden drop shows that a change to pruning or reductions broke tactics;
// the count is not a measure of strength.

#include <string>
#include <vector>

#include "board.h"
#include "run_control.h"
#include "search_params.h"

inline constexpr int DEFAULT_WAC_DEPTH = 10;

enum class WacMode {
    Depth,
    Nodes,
    DepthPv,
};

struct WacRequest {
    WacMode mode = WacMode::Depth;
    int64_t budget = DEFAULT_WAC_DEPTH;
};

// One suite entry: a position, its accepted best moves (SAN), and its id.
struct WacPosition {
    std::string fen;
    std::vector<std::string> best_moves;
    std::string id;
};

// The embedded suite as positions. EPD has no move counters, so "0 1" is
// appended; a malformed line is skipped, and the test asserts that all 300
// parse.
std::vector<WacPosition> wac_positions();

// Whether `mv` is the move a SAN names: castling, promotions, captures, check
// marks and disambiguation. Legality and uniqueness are the caller's, since
// `mv` comes from the search.
bool wac_san_matches(const Board& board, Move mv, const std::string& san);

// Whether `mv` (legal in `board`) is one of the accepted SAN best moves.
bool wac_move_matches_any(const Board& board, Move mv,
                          const std::vector<std::string>& best_moves);

// Parses `wac [depth]`, `wac nodes N` or `wac depthpv N`: a fixed depth, fixed
// work, or a number of completed iterations.
bool parse_wac_request(const std::string& args, WacRequest& request,
                       std::string& error);

// Runs the suite on one thread and prints a record per position and a summary.
// Takes the engine's live SearchParams, since defaults would silently ignore
// every option set. `control` stops the run between or inside searches; a
// stopped run says so and prints no summary.
void run_wac(const WacRequest& request = WacRequest{},
             const SearchParams& params = SearchParams{},
             const RunControl& control = RunControl{});
