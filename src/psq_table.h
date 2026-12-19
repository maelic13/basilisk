#pragma once

// The baked material and piece-square table, by piece and square, in White's
// view; the empty square's row is zero, and make adds it without asking.
// init_eval_tables() writes it and advances g_eval_tables_generation, and a
// position's sum from an older generation is never served.

#include "types.h"

struct PieceSquareValue {
    int mg = 0, eg = 0;
};

extern PieceSquareValue PIECE_SQUARE[PIECE_NB][SQUARE_NB];
extern int g_eval_tables_generation;
