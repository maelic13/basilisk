// The scale of printed scores: +100 wins half the games at every material, the
// rates are a distribution, and printing them changes nothing the search does.

#include "attacks.h"
#include "bitboard.h"
#include "board.h"
#include "eval.h"
#include "search.h"
#include "test_harness.h"
#include "tt.h"
#include "win_rate.h"
#include "zobrist.h"
#include <atomic>
#include <cstdlib>
#include <memory>
#include <string>
#include <string_view>
#include <vector>

static constexpr const char* START = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
static constexpr int kEvaluationMax = tablebaseWinInMaxPly - 1;
// Both sides' material tops out with every pawn promoted: 78 - 16 + 16 x 9.
static constexpr int kMostMaterial = 206;

static Board board_of(const char* fen) {
    Board board;
    board.set_fen(fen);
    return board;
}

static std::string triple(const WinDrawLoss& r) {
    return std::to_string(r.win) + " " + std::to_string(r.draw) + " " + std::to_string(r.loss);
}

// The wdl field of an info line, "" without one.
static std::string wdl_of(const std::string& line) {
    const size_t at = line.find(" wdl ");
    if (at == std::string::npos)
        return "";
    const size_t end = line.find(" nodes ", at);
    return line.substr(at + 5, end - at - 5);
}

static void test_scale() {
    begin_section("score scale: +100 wins half the games at every material");
    for (int material = 0; material <= kMostMaterial; ++material) {
        const ScoreScale scale(material);
        int even = 0;
        while (scale.rates(even).win < 500)
            ++even;
        EXPECT(std::abs(scale.to_cp(even) - 100) <= 1);
        EXPECT(std::abs(scale.rates(even).win - 500) <= 5);
    }
    end_section();

    begin_section("score scale: zero stays zero, a better score never prints lower, the sides mirror");
    for (int material = 0; material <= kMostMaterial; ++material) {
        const ScoreScale scale(material);
        EXPECT_EQ(scale.to_cp(0), 0);
        bool monotone = true, mirrored = true;
        for (int v = -2000; v <= 2000; ++v) {
            monotone = monotone && scale.to_cp(v) >= scale.to_cp(v - 1);
            mirrored = mirrored && scale.to_cp(-v) == -scale.to_cp(v);
        }
        EXPECT(monotone && mirrored);
    }
    end_section();

    // From the constants by hand, outside the engine.
    begin_section("score scale: values worked out from the constants");
    EXPECT_EQ(ScoreScale(58).to_cp(132), 100);
    EXPECT_EQ(ScoreScale(58).to_cp(-45), -34);
    EXPECT_EQ(ScoreScale(17).to_cp(250), 122);
    EXPECT_EQ(ScoreScale(40).to_cp(-500), -360);
    EXPECT_EQ(ScoreScale(78).to_cp(31), 26);
    EXPECT_STR(triple(ScoreScale(58).rates(31)), "154 786 60");
    EXPECT_STR(triple(ScoreScale(17).rates(250)), "687 313 0");
    EXPECT_STR(triple(ScoreScale(78).rates(-45)), "121 591 288");
    end_section();

    begin_section("score scale: the root's material sets it, both sides counted");
    const auto same = [](const char* fen, int material) {
        const ScoreScale from_board(board_of(fen)), from_count(material);
        for (int v : {-700, -90, 33, 400})
            if (from_board.to_cp(v) != from_count.to_cp(v)
                || triple(from_board.rates(v)) != triple(from_count.rates(v)))
                return false;
        return true;
    };
    EXPECT(same(START, 78));
    EXPECT(same("4k3/8/8/8/8/8/PPPP4/QQRRK3 w - - 0 1", 32));
    EXPECT(same("4k2q/8/8/3b4/8/2N5/PP6/R3K3 w - - 0 1", 22));
    EXPECT(!same(START, 58));
    // Below the fit's range and above it, its ends.
    EXPECT(same("4k3/8/8/8/8/8/P7/4K3 w - - 0 1", 17));
    EXPECT(same("QQQQk3/8/8/8/8/8/8/QQQQKQ2 b - - 0 1", 78));
    end_section();
}

static void test_rates() {
    begin_section("win rates: a distribution at every material and score, mirrored, ordered");
    for (int material = 0; material <= kMostMaterial; ++material) {
        const ScoreScale scale(material);
        bool sound = true;
        WinDrawLoss before = scale.rates(-kEvaluationMax);
        for (int v = -kEvaluationMax; v <= kEvaluationMax; v += std::abs(v) < 1500 ? 1 : 97) {
            const WinDrawLoss r = scale.rates(v), m = scale.rates(-v);
            sound = sound && r.win >= 0 && r.draw >= 0 && r.loss >= 0
                 && r.win + r.draw + r.loss == 1000
                 && r.win == m.loss && r.loss == m.win && r.draw == m.draw
                 && r.win >= before.win && r.loss <= before.loss;
            before = r;
        }
        EXPECT(sound);
    }
    end_section();

    begin_section("win rates: a mate and a tablebase result are certain");
    for (int material : {3, 58, 78}) {
        const ScoreScale scale(material);
        EXPECT_STR(triple(scale.rates(MATE_SCORE - 3)), "1000 0 0");
        EXPECT_STR(triple(scale.rates(-(tablebaseValue - 40))), "0 0 1000");
    }
    end_section();
}

static void test_field() {
    const ScoreScale scale(58);
    const auto line = [&](bool shown, int score, std::string_view bound) {
        return format_info_line(scale, shown, 9, 14, 1, score, bound, 1000, 0.5, 0, 7,
                                {make_move(E2, E4)});
    };
    begin_section("wdl field: after the score and its bound, only when asked for");
    EXPECT_STR(line(false, 31, {}), "info depth 9 seldepth 14 multipv 1 score cp 24 nodes 1000 nps 2000 "
                                    "hashfull 7 tbhits 0 time 500 pv e2e4");
    EXPECT_STR(line(true, 31, {}), "info depth 9 seldepth 14 multipv 1 score cp 24 wdl 154 786 60 "
                                   "nodes 1000 nps 2000 hashfull 7 tbhits 0 time 500 pv e2e4");
    EXPECT(line(true, 31, "lowerbound").find(" score cp 24 lowerbound wdl 154 786 60 nodes ")
           != std::string::npos);
    EXPECT(line(false, 31, "lowerbound").find("wdl") == std::string::npos);
    end_section();

    begin_section("wdl field: mates and tablebase results keep their own score");
    EXPECT(line(true, MATE_SCORE - 3, {}).find(" score mate 2 wdl 1000 0 0 nodes ") != std::string::npos);
    EXPECT(line(true, -(tablebaseValue - 2), {}).find(" score cp -19998 wdl 0 0 1000 nodes ")
           != std::string::npos);
    end_section();
}

// Everything a search line says but the clock.
static std::string without_time(std::string line) {
    for (const char* key : {" nps ", " time "}) {
        const size_t at = line.find(key);
        if (at == std::string::npos)
            continue;
        const size_t end = line.find(' ', at + std::string(key).size());
        line.erase(at, end == std::string::npos ? std::string::npos : end - at);
    }
    return line;
}

static void test_search_is_unchanged() {
    struct Run {
        SearchResult result;
        std::vector<std::string> lines;
    };
    const auto run = [](const char* fen, bool shown) {
        TranspositionTable tt(4);
        std::atomic_bool stop{false};
        Run out;
        SearchLimits limits;
        limits.depth = 10;
        limits.multipv = 2;
        limits.show_wdl = shown;
        limits.bound_line_after = 0;
        auto searcher = std::make_unique<Searcher>(tt, stop, [&](const std::string& info) {
            if (info.rfind("info depth", 0) == 0)
                out.lines.push_back(info);
        });
        out.result = searcher->search(board_of(fen), limits);
        return out;
    };
    for (const char* fen : {"r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
                            "8/5k2/3p4/1p1Pp2p/pP2Pp1P/P4P1K/8/8 b - - 99 50",
                            "7k/8/8/8/8/8/5R2/6RK w - - 0 1"}) {
        begin_section("wdl field: the search is the same with it and without");
        const Run off = run(fen, false), on = run(fen, true);
        EXPECT_EQ(on.result.nodes, off.result.nodes);
        EXPECT_EQ(on.result.score, off.result.score);
        EXPECT(on.result.bestmove == off.result.bestmove);
        EXPECT_EQ(on.lines.size(), off.lines.size());
        EXPECT(!on.lines.empty());
        bool same = on.lines.size() == off.lines.size();
        for (size_t i = 0; same && i < on.lines.size(); ++i) {
            const std::string field = wdl_of(on.lines[i]);
            EXPECT(!field.empty() && wdl_of(off.lines[i]).empty());
            std::string bare = on.lines[i];
            bare.erase(bare.find(" wdl "), 5 + field.size());
            same = without_time(bare) == without_time(off.lines[i]);
        }
        EXPECT(same);
        end_section();
    }
}

int main() {
    init_bitboards();
    init_attacks();
    Zobrist::init();
    init_eval_tables();

    std::printf("Printed score and win rates\n");
    test_scale();
    test_rates();
    test_field();
    test_search_is_unchanged();
    return harness_summary();
}
