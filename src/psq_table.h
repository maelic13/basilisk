#pragma once

// The baked material and piece-square table, by piece and square, in White's
// view: a black piece's entry is negative, so a position's sum needs no sign.
// The empty square's row is zero, and make adds it without asking.
// init_eval_tables() writes it from g_eval_params and advances
// g_eval_tables_generation; both are defined with the board, which keeps each
// position's sums of the table. A sum built under an older generation is
// never served.

#include "types.h"

struct PieceSquareValue {
    int mg = 0, eg = 0;
};

extern PieceSquareValue PIECE_SQUARE[PIECE_NB][SQUARE_NB];
extern int g_eval_tables_generation;
