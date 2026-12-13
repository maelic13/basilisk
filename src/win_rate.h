#pragma once

// The scale of printed scores. The search works in internal units, which mean
// different things at different material; a GUI gets `cp` on a scale where +100
// wins half the games, and with UCI_ShowWDL the win, draw and loss rates.
// Output only: nothing here may feed a search or a clock decision.

class Board;

// Games out of a thousand, from the side to move. They sum to 1,000.
struct WinDrawLoss {
    int win  = 0;
    int draw = 0;
    int loss = 0;
};

// The scale at one root position, whose material sets it for every line of
// that search.
class ScoreScale {
public:
    explicit ScoreScale(const Board& root);
    // `material` counts both sides: pawns + 3 (knights + bishops) + 5 rooks
    // + 9 queens.
    explicit ScoreScale(int material);

    // For evaluations only: mates and tablebase results print on their own
    // scales.
    [[nodiscard]] int to_cp(int score) const;
    // Any score; a mate or a tablebase result is a certain one.
    [[nodiscard]] WinDrawLoss rates(int score) const;

private:
    double even_;     // the score that wins half the games
    double spread_;   // how many units one step of the logistic curve takes
};
