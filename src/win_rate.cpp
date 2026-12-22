#include "win_rate.h"
#include "bitboard.h"
#include "board.h"
#include <algorithm>
#include <cmath>

// A score v wins 1 / (1 + exp((a - v) / b)) of the games and loses the same at
// -v, with a and b cubics in the material, highest power first. Fitted on
// Basilisk's own games by tools/wdl_fit.py, whose --check compares them with a
// fit.
static constexpr double kWinRateA[4] = {-202.16901416, 600.00020543, -600.21695619, 333.95331420};
static constexpr double kWinRateB[4] = {1.69818078, 60.20256309, -78.31405839, 75.56071356};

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
