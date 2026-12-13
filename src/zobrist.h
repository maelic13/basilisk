#pragma once

#include "move.h"
#include "types.h"

namespace Zobrist {
    // PieceKeys[piece][square], by the mailbox's own piece code. The rows of
    // the codes that name no piece are zero, so an empty square's key can be
    // folded in without asking whether the square was empty.
    inline constexpr int PIECE_CODES = 16;
    extern Key PieceKeys[PIECE_CODES][SQUARE_NB];
    extern Key SideKey;
    extern Key CastlingKeys[16];
    // By the en-passant square, its file's key; SQ_NONE's is zero.
    extern Key EpKeys[SQUARE_NB + 1];

    void init();

    // The keys of one piece type of one colour.
    inline Key piece_key(Color c, PieceType pt, int s) { return PieceKeys[make_piece(c, pt)][s]; }

    // Cuckoo tables (the upcoming-repetition test, Marcel van Kervinck's
    // method in Stockfish's form): for every move of a non-pawn piece between
    // two squares on an empty board, the key piece(from) ^ piece(to) ^ side
    // and the move from the lower square, each in one of its two slots.
    // init() builds them and asserts all CUCKOO_MOVES placed.
    inline constexpr int CUCKOO_SIZE  = 8192;
    inline constexpr int CUCKOO_MOVES = 3668;
    extern Key  Cuckoo[CUCKOO_SIZE];
    extern Move CuckooMove[CUCKOO_SIZE];
    inline int cuckoo_h1(Key h) { return int(h & 0x1fff); }
    inline int cuckoo_h2(Key h) { return int((h >> 16) & 0x1fff); }
}
