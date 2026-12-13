#include "win_rate.h"
#include "bitboard.h"
#include "board.h"
#include <algorithm>
#include <cmath>

// Stockfish's win-rate model: a score v wins 1 / (1 + exp((a - v) / b)) of the
// games and loses the same at -v, with a and b cubics in the material. The
// constants are Basilisk's, highest power first, fitted on its own games by
// tools/wdl_fit.py, whose --check compares them with a fit.
static constexpr double kWinRateA[4] = {-344.69988689, 977.21149533, -913.33160462, 418.89711849};
static constexpr double kWinRateB[4] = {-23.55823663, 125.29100992, -133.34028715, 93.31633172};

// The fit has no data outside this range, where a cubic would run away.
static constexpr int kMaterialMin    = 17;
static constexpr int kMaterialMax    = 78;
static constexpr int kMaterialAnchor = 58;

static constexpr double cubic(const double (&c)[4], double x) {
    return ((c[0] * x + c[1]) * x + c[2]) * x + c[3];
}

static int material_count(const Board& board) {
    const auto count = [&](PieceType pt) {
        return popcount(board.piece_bb(WHITE, pt) | board.piece_bb(BLACK, pt));
    };
    return count(PAWN) + 3 * (count(KNIGHT) + count(BISHOP)) + 5 * count(ROOK) + 9 * count(QUEEN);
}

ScoreScale::ScoreScale(const Board& root) : ScoreScale(material_count(root)) {}

ScoreScale::ScoreScale(int material) {
    const double x = double(std::clamp(material, kMaterialMin, kMaterialMax)) / kMaterialAnchor;
    even_   = cubic(kWinRateA, x);
    spread_ = cubic(kWinRateB, x);
}

int ScoreScale::to_cp(int score) const {
    return int(std::round(100.0 * score / even_));
}

WinDrawLoss ScoreScale::rates(int score) const {
    const auto permille = [&](int v) {
        return int(std::lround(1000.0 / (1.0 + std::exp((even_ - v) / spread_))));
    };
    WinDrawLoss out;
    out.win  = permille(score);
    out.loss = permille(-score);
    out.draw = 1000 - out.win - out.loss;
    return out;
}
