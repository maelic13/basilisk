#pragma once

#include "board.h"

#include <functional>
#include <optional>
#include <string>
#include <vector>

namespace Syzygy {

enum class Wdl : int {
    Loss = -2,
    BlessedLoss = -1,
    Draw = 0,
    CursedWin = 1,
    Win = 2,
};

struct RootProbeResult {
    Move bestmove = MOVE_NONE;
    int score = 0;
    int rank = 0;
    bool used_dtz = false;
};

struct RootMoveInfo {
    Move bestmove = MOVE_NONE;
    int score = 0;
    // What the root prints for this move: `score`, except that a win or loss
    // the rule-50 counter spoils shows 1 to 49 centipawns by its distance to
    // the border. Display only.
    int display = 0;
    int rank = 0;
    bool used_dtz = false;
};

bool init(const std::string& path);
void clear();
bool enabled();
int largest();
int wdl_file_count();
int dtz_file_count();
std::string path();
// Tables that failed to map at their first probe since the program
// started; each is skipped, its probes failing.
int map_failures();

bool can_probe_wdl(const Board& board, int probe_limit = 7, bool use_rule50 = true);
bool can_probe_root(const Board& board, int probe_limit = 7);

std::optional<Wdl> probe_wdl(const Board& board, int probe_limit = 7, bool use_rule50 = true);
std::optional<RootProbeResult> probe_root(const Board& board, bool use_rule50,
                                          int probe_limit = 7);
// find_preferred = false skips the extra tb_probe_root() call that only breaks
// ties between equally ranked moves -- half the cost, for callers that do not
// need that tie-break.
std::vector<RootMoveInfo> probe_root_moves(const Board& board, bool use_rule50,
                                           int probe_limit = 7, bool rank_dtz = false,
                                           bool find_preferred = true);

struct PvExtension {
    std::vector<Move> pv;
    bool ends_in_draw = false;  // the line ends in a fifty-move draw: show score 0
    bool timed_out    = false;  // time_abort() cut the extension short
};

// Extends a line whose score is a decisive tablebase score. It keeps the
// searched line while every move holds the best tablebase rank, then continues
// toward mate with minimal-DTZ moves, preferring those that leave the opponent
// few replies. The result is plausible play, not a proven mate. time_abort()
// is polled throughout.
PvExtension extend_pv(const Board& root, const std::vector<Move>& pv, bool use_rule50,
                      int probe_limit, const std::function<bool()>& time_abort);

} // namespace Syzygy
