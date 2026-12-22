// The root's tablebase ranking. Clean wins rank the same, except by DTZ where it
// counts to mate (KQ-K) and once the game has repeated (KP-K), so that only
// moves that make progress stay best. A win that repeats a position a third
// time, or lets a reply do so, ranks as a draw.

#include "attacks.h"
#include "bitboard.h"
#include "board.h"
#include "move.h"
#include "syzygy.h"
#include "syzygy_fixture.h"
#include "zobrist.h"

#include <algorithm>
#include <cstdio>
#include <initializer_list>
#include <set>
#include <string>
#include <vector>

namespace {

bool play(Board& board, const std::string& uci) {
    MoveList legal;
    board.gen_legal(legal);
    for (Move move : legal) {
        if (move_to_uci(move) == uci) {
            board.make_move(move);
            return true;
        }
    }
    return false;
}

// The best rank's moves after `moves` from `fen`; empty on a harness error.
std::set<std::string> best_rank_after(const char* fen, std::initializer_list<const char*> moves,
                                      size_t root_moves) {
    Board board;
    board.set_fen(fen);
    for (const char* uci : moves) {
        if (!play(board, uci)) {
            std::printf("HARNESS ERROR: %s is not legal\n", uci);
            return {};
        }
    }
    const std::vector<Syzygy::RootMoveInfo> ranked = Syzygy::probe_root_moves(board, true, 7, true);
    if (ranked.size() != root_moves) {
        std::printf("HARNESS ERROR: %zu root moves ranked, expected %zu\n", ranked.size(), root_moves);
        return {};
    }
    const int best = std::max_element(ranked.begin(), ranked.end(),
                                       [](const auto& a, const auto& b) { return a.rank < b.rank; })->rank;
    std::set<std::string> best_rank;
    for (const auto& move : ranked)
        if (move.rank == best)
            best_rank.insert(move_to_uci(move.bestmove));
    return best_rank;
}

std::string joined(const std::set<std::string>& moves) {
    std::string out;
    for (const auto& uci : moves)
        out += " " + uci;
    return out;
}

}  // namespace

int main() {
    init_bitboards();
    init_attacks();
    Zobrist::init();

#ifdef _WIN32
    const std::string separator = ";";
#else
    const std::string separator = ":";
#endif
    if (!Syzygy::init(syzygy_fixture_path().string() + separator + kpk_fixture_path().string())
        || Syzygy::largest() != 3 || Syzygy::dtz_file_count() != 2) {
        std::printf("HARNESS ERROR: the KQvK and KPvK fixtures did not load\n");
        return 2;
    }

    const auto to_mate = best_rank_after("8/8/8/4k3/8/8/8/K2Q4 w - - 0 1", {}, 23);
    const char* const pawn_ending = "8/8/8/8/3K4/8/4P3/k7 w - - 0 1";
    const auto even = best_rank_after(pawn_ending, {}, 10);
    const auto by_dtz = best_rank_after(pawn_ending, {"d4d5", "a1a2", "d5d4", "a2a1"}, 10);
    const auto threefold = best_rank_after("8/8/8/4k3/8/8/6Q1/K7 w - - 0 1",
        {"g2f3", "e5e6", "f3d1", "e6e5", "d1f3", "e5e6", "f3d1", "e6e5"}, 23);
    if (to_mate.empty() || even.empty() || by_dtz.empty() || threefold.empty())
        return 2;

    const std::set<std::string> nearest{"d1h5", "d1f3", "d1f1", "a1b2", "a1a2"};
    const std::set<std::string> nearest_but_f3{"d1h5", "d1f1", "a1b2", "a1a2"};
    const std::set<std::string> pawn_moves{"e2e3", "e2e4"};
    const bool ok_mate = to_mate == nearest;
    const bool ok_even = even.size() == 10;
    const bool ok_dtz = by_dtz == pawn_moves;
    const bool ok_threefold = threefold == nearest_but_f3;
    std::printf("%s: best rank where DTZ counts to mate:%s\n", ok_mate ? "ok" : "FAILED", joined(to_mate).c_str());
    std::printf("%s: best rank of ten clean wins:%s\n", ok_even ? "ok" : "FAILED", joined(even).c_str());
    std::printf("%s: best rank after a repetition:%s\n", ok_dtz ? "ok" : "FAILED", joined(by_dtz).c_str());
    std::printf("%s: best rank when Qf3 repeats a position a third time:%s\n",
                ok_threefold ? "ok" : "FAILED", joined(threefold).c_str());
    return ok_mate && ok_even && ok_dtz && ok_threefold ? 0 : 1;
}
