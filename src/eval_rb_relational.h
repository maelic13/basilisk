#pragma once

// The relational tables: values indexed by a relation between two things on
// the board. Two own pawns and an own with an enemy pawn, by their files and
// ranks; who stands on a passer's block square; and, while no queen is on the
// board, a correction of the mobility tables and of the piece-square tables.
//
// A table's slots are its cells, in the order tools/texel/relational.py counts
// them in. Squares that a symmetry makes one relation share a cell: the
// left-right mirror of a pair of pawns, and an enemy pair read from the other
// side, which is the same cell with the opposite sign.
// Part of the evaluator's single translation unit: included by src/eval.cpp
// alone. Include it nowhere else.

#include "eval_rb_common.h"

#ifdef BASILISK_EVAL_RELATIONAL

namespace rb {

inline constexpr int PAWN_SQUARES = 48;       // a2 to h7, from 0
inline constexpr int PAIR_FILES = 2;          // two pawns further apart have no cell
inline constexpr int OWN_PAIR_CELLS = 297;
inline constexpr int ENEMY_PAIR_CELLS = 279;

// The files a pawn's pairs are counted on: its own and two on each side.
inline constexpr std::array<Bitboard, FILE_NB> PAIR_FILE_MASK = [] {
    std::array<Bitboard, FILE_NB> out{};
    for (int f = 0; f < FILE_NB; f++)
        for (int g = 0; g < FILE_NB; g++)
            if (f - g <= PAIR_FILES && g - f <= PAIR_FILES)
                out[size_t(f)] |= file_bb(g);
    return out;
}();

// A pair of pawns' cell, signed: cell + 1 for the cell itself, its negative
// for the cell with the opposite sign, 0 for a pair that has none.
using PairCells = std::array<std::array<int16_t, PAWN_SQUARES>, PAWN_SQUARES>;

// A pair's key in base 8, ordered as the tuple (file, rank, file, rank).
constexpr int pair_key(int a, int b) {
    return ((a % 8) * 8 + a / 8) * 64 + (b % 8) * 8 + b / 8;
}

// The pawn square from the other side, and its left-right mirror.
constexpr int pair_flip(int s) { return (5 - s / 8) * 8 + s % 8; }
constexpr int pair_mirror(int s) { return s ^ 7; }

// The cells of the pairs, numbered in the keys' order. `choose` gives a pair's
// smallest key over the pairs that are one relation with it, and its sign; a
// sign of 0 is a relation that is its own negative, which scores nothing.
template<typename Choose>
constexpr PairCells number_pairs(Choose choose, int& cells) {
    std::array<int16_t, 4096> number{};
    PairCells out{};
    auto near = [](int a, int b) {
        const int d = a % 8 - b % 8;
        return a != b && -PAIR_FILES <= d && d <= PAIR_FILES;
    };
    for (int a = 0; a < PAWN_SQUARES; a++)
        for (int b = 0; b < PAWN_SQUARES; b++)
            if (near(a, b))
                if (const auto [key, sign] = choose(a, b); sign)
                    number[size_t(key)] = 1;
    cells = 0;
    for (int16_t& n : number)
        if (n)
            n = int16_t(++cells);
    for (int a = 0; a < PAWN_SQUARES; a++)
        for (int b = 0; b < PAWN_SQUARES; b++)
            if (near(a, b)) {
                const auto [key, sign] = choose(a, b);
                out[size_t(a)][size_t(b)] = int16_t(sign * number[size_t(key)]);
            }
    return out;
}

struct PairKey {
    int key, sign;
};

// Two own pawns: unordered, and one relation with the left-right mirror.
constexpr PairKey own_pair_key(int a, int b) {
    auto ordered = [](int x, int y) {
        const int one = pair_key(x, y), two = pair_key(y, x);
        return one < two ? one : two;
    };
    const int here = ordered(a, b), there = ordered(pair_mirror(a), pair_mirror(b));
    return {here < there ? here : there, 1};
}

// Our pawn and theirs, both from our side: one relation with the mirror, and
// with the pair as they see it, which counts against us.
constexpr PairKey enemy_pair_key(int a, int b) {
    PairKey best{4096, 0};
    auto consider = [&](int key, int sign) {
        if (key < best.key)
            best = {key, sign};
        else if (key == best.key && sign != best.sign)
            best.sign = 0;
    };
    consider(pair_key(a, b), 1);
    consider(pair_key(pair_mirror(a), pair_mirror(b)), 1);
    consider(pair_key(pair_flip(b), pair_flip(a)), -1);
    consider(pair_key(pair_mirror(pair_flip(b)), pair_mirror(pair_flip(a))), -1);
    return best;
}

struct NumberedPairs {
    PairCells cell{};
    int cells = 0;
};
inline constexpr NumberedPairs OWN_PAIRS = [] {
    NumberedPairs out;
    out.cell = number_pairs(own_pair_key, out.cells);
    return out;
}();
inline constexpr NumberedPairs ENEMY_PAIRS = [] {
    NumberedPairs out;
    out.cell = number_pairs(enemy_pair_key, out.cells);
    return out;
}();
static_assert(OWN_PAIRS.cells == OWN_PAIR_CELLS && ENEMY_PAIRS.cells == ENEMY_PAIR_CELLS);

// ---- The other tables' cells ---------------------------------------------------
// The passer's relative rank, 3 to 6, and who stands before it: their knight,
// bishop, rook, queen or king, or a piece of ours.
inline constexpr int BLOCKED_BY_OURS = 5;
inline constexpr int passer_blocker_index(int r, int who) { return (r - 3) * 6 + who; }

// The mobility count of a knight, a bishop or a rook.
template<PieceType Pt>
inline constexpr int queenless_mobility_index(int mob) {
    return (Pt == KNIGHT ? 0 : Pt == BISHOP ? 9 : 23) + mob;
}

// A pawn's, knight's, bishop's, rook's or king's square from its own side.
inline constexpr int queenless_square_index(PieceType pt, int s) {
    return pt == PAWN ? s - 8 : PAWN_SQUARES + 64 * (pt == KING ? 3 : int(pt) - int(KNIGHT)) + s;
}

// ---- The tables as the evaluation reads them -----------------------------------
// The slots spread over the squares, in White's sign, by init_relational_tables.
struct Halves {
    int16_t mg, eg;
};
inline Halves OWN_PAIR[PAWN_SQUARES][PAWN_SQUARES];
inline Halves ENEMY_PAIR[PAWN_SQUARES][PAWN_SQUARES];
inline Halves QUEENLESS_SQUARE[PIECE_NB][SQUARE_NB];

inline void init_relational_tables(const EvalParams& p) {
    // A value past the half's range is held at its end, where the tuner's
    // reconstruction of the score no longer agrees and says so.
    auto halves = [](int mg, int eg) {
        auto half = [](int v) { return int16_t(std::clamp(v, -32767, 32767)); };
        return Halves{half(mg), half(eg)};
    };
    auto pair = [&](int cell, const int* mg, const int* eg) {
        if (!cell)
            return Halves{0, 0};
        const int i = std::abs(cell) - 1, sign = cell > 0 ? 1 : -1;
        return halves(sign * mg[i], sign * eg[i]);
    };
    for (size_t a = 0; a < PAWN_SQUARES; a++)
        for (size_t b = 0; b < PAWN_SQUARES; b++) {
            OWN_PAIR[a][b] = pair(OWN_PAIRS.cell[a][b], p.pawn_pair_own_mg, p.pawn_pair_own_eg);
            ENEMY_PAIR[a][b] = pair(ENEMY_PAIRS.cell[a][b], p.pawn_pair_enemy_mg, p.pawn_pair_enemy_eg);
        }
    for (PieceType pt : {PAWN, KNIGHT, BISHOP, ROOK, KING})
        for (int s = pt == PAWN ? 8 : 0; s < (pt == PAWN ? 56 : 64); s++) {
            const int i = queenless_square_index(pt, s);
            QUEENLESS_SQUARE[make_piece(WHITE, pt)][s] = halves(p.pst_queenless_mg[i], p.pst_queenless_eg[i]);
            QUEENLESS_SQUARE[make_piece(BLACK, pt)][s ^ 56] = halves(-p.pst_queenless_mg[i], -p.pst_queenless_eg[i]);
        }
}

// ---- The terms -------------------------------------------------------------------
// The pawn on s with those of `others`, our own pawns, each pair once.
template<Color Us>
Score own_pairs(Square s, Bitboard others) {
    constexpr int VIEW = Us == WHITE ? 0 : 56;
    const int a = (int(s) ^ VIEW) - 8;
    Score score;
    for (Bitboard bb = others & PAIR_FILE_MASK[size_t(file_of(s))]; bb; ) {
        const int b = (pop_lsb(bb) ^ VIEW) - 8;
        const Halves h = OWN_PAIR[a][b];
        score += Score{h.mg, h.eg};
        RB_TR2(PawnPairOwn, OWN_PAIRS.cell[size_t(a)][size_t(b)] - 1, SIGN<Us>);
    }
    return score;
}

// White's pawn on s with Black's pawns. The table holds both sides' reading
// of a pair, so White's pawns alone give White's count less Black's.
inline Score enemy_pairs(Square s, Bitboard black_pawns) {
    const int a = int(s) - 8;
    Score score;
    for (Bitboard bb = black_pawns & PAIR_FILE_MASK[size_t(file_of(s))]; bb; ) {
        const int b = pop_lsb(bb) - 8;
        const Halves h = ENEMY_PAIR[a][b];
        score += Score{h.mg, h.eg};
#ifdef TEXEL_TRACE
        if (const int cell = ENEMY_PAIRS.cell[size_t(a)][size_t(b)])
            RB_TR2(PawnPairEnemy, std::abs(cell) - 1, cell > 0 ? 1 : -1);
#endif
    }
    return score;
}

// The pieces' squares on a board without a queen, White's less Black's: one
// walk over the board, since a loop a piece type would run mostly to its end.
inline Score queenless_squares(const Board& b) {
    Score score;
    for (Bitboard bb = b.all_pieces(); bb; ) {
        const int s = pop_lsb(bb);
        const Piece pc = b.piece_on(s);
        const Halves h = QUEENLESS_SQUARE[pc][s];
        score += Score{h.mg, h.eg};
#ifdef TEXEL_TRACE
        const bool white = color_of(pc) == WHITE;
        RB_TR2(PstQueenless, queenless_square_index(type_of(pc), white ? s : s ^ 56), white ? 1 : -1);
#endif
    }
    return score;
}

} // namespace rb

#endif // BASILISK_EVAL_RELATIONAL
