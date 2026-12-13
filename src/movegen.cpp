// Legal move generation.
//
// The order of the moves is part of the search: a picker that sorts stably or
// only in part leaves ties and its tail in it. It is Stockfish's (feb944e2's
// movegen.cpp), squares lowest first throughout:
//
//   1. pawns: single pushes, double pushes; from the seventh rank the captures
//      up-right, the captures up-left, then the pushes, each promoting to a
//      queen, rook, bishop and knight; then the other captures up-right and
//      up-left, then en passant by capturing pawn. Up-right is White's
//      north-east and Black's south-west;
//   2. knights, bishops, rooks, queens; within a type the free pieces, then
//      the pinned ones;
//   3. the king; then castling, king's side first.
//
// The capture stage holds the captures and, of a promoting push, the queen
// alone; the quiet stage holds the rest. Every legal move is the two stages
// one after the other, except in check, where each piece's answers come
// together.

#include "board.h"

namespace {

// Moves are written STRIDE at a time without asking how many there are: the
// slots past the last are overwritten by the next piece or left behind by the
// count. A loop that stopped at the last move would be mispredicted about
// once a piece. A piece has few captures and more quiets.
constexpr int CAPTURE_STRIDE = 2;
constexpr int QUIET_STRIDE   = 4;
// Nothing is written: the list's end alone is wanted, for its length.
constexpr int COUNT_ONLY     = 0;

template<bool Quiets, bool Count>
constexpr int STRIDE_FOR = Count ? COUNT_ONLY : Quiets ? QUIET_STRIDE : CAPTURE_STRIDE;

template<int STRIDE, class Encode>
[[gnu::always_inline]] inline Move* write_each(Move* out, Bitboard targets, Encode&& encode) {
    Move* const end = out + popcount(targets);
    if constexpr (STRIDE == COUNT_ONLY)
        return end;
    else do {
        for (int i = 0; i < STRIDE; ++i) {
            out[i] = Move(encode(std::countr_zero(targets)));
            targets &= targets - 1;
        }
        out += STRIDE;
    } while (targets);
    return end;
}

template<int STRIDE>
[[gnu::always_inline]] inline Move* write_moves(Move* out, Square from, Bitboard targets) {
    return write_each<STRIDE>(out, targets, [from](int to) { return from | to << 6; });
}

// The same for pawns that all moved by `step`.
template<int STRIDE>
[[gnu::always_inline]] inline Move* write_pawn_moves(Move* out, int step, Bitboard targets) {
    return write_each<STRIDE>(out, targets, [step](int to) { return (to - step) | to << 6; });
}

template<bool Queen, bool Under, bool Count>
Move* write_promotions(Move* out, int step, Bitboard targets) {
    if constexpr (Count)
        return out + popcount(targets) * (Queen + 3 * Under);
    while (targets) {
        const Square to = Square(pop_lsb(targets)), from = to - step;
        if constexpr (Queen)
            *out++ = make_promotion(from, to, QUEEN);
        if constexpr (Under) {
            *out++ = make_promotion(from, to, ROOK);
            *out++ = make_promotion(from, to, BISHOP);
            *out++ = make_promotion(from, to, KNIGHT);
        }
    }
    return out;
}

constexpr Bitboard file_through(Square s) { return 0x0101010101010101ULL << file_of(s); }

} // namespace

// `blocks` is, in check, the squares between the checker and the king.
template<Color Us, bool Captures, bool Quiets, bool InCheck, bool Count>
Move* Board::generate_pawns(Move* out, Bitboard pinned, Bitboard blocks) const noexcept {
    constexpr int       STRIDE  = STRIDE_FOR<Quiets, Count>;
    constexpr Color     Them    = Us == WHITE ? BLACK : WHITE;
    constexpr Direction Up      = Us == WHITE ? NORTH : SOUTH;
    constexpr Direction UpRight = Us == WHITE ? NORTH_EAST : SOUTH_WEST;
    constexpr Direction UpLeft  = Us == WHITE ? NORTH_WEST : SOUTH_EAST;
    constexpr Bitboard  Rank7   = Us == WHITE ? 0x00FF000000000000ULL : 0x000000000000FF00ULL;
    constexpr Bitboard  Rank3   = Us == WHITE ? 0x0000000000FF0000ULL : 0x0000FF0000000000ULL;

    const Bitboard pawns  = piece_bb(Us, PAWN);
    const Bitboard empty  = ~all_pieces();
    const Bitboard enemies = InCheck ? checking_pieces() : by_color_[Them];

    // A pinned pawn pushes only on its king's file and captures only along the
    // diagonal it shares with the king.
    Bitboard pushers = pawns, right = pawns, left = pawns;
    if (pawns & pinned) [[unlikely]] {
        const Square k = king_square(Us);
        pushers &= ~pinned | file_through(k);
        right   &= ~pinned | DiagonalRays[k];
        left    &= ~pinned | AntidiagonalRays[k];
    }

    if constexpr (Quiets) {
        Bitboard one = shift<Up>(pushers & ~Rank7) & empty;
        Bitboard two = shift<Up>(one & Rank3) & empty;
        if constexpr (InCheck) {
            one &= blocks;
            two &= blocks;
        }
        out = write_pawn_moves<STRIDE>(out, Up, one);
        out = write_pawn_moves<STRIDE>(out, 2 * Up, two);
    }

    if (pawns & Rank7) [[unlikely]] {
        if constexpr (Captures) {
            out = write_promotions<true, true, Count>(out, UpRight, shift<UpRight>(right & Rank7) & enemies);
            out = write_promotions<true, true, Count>(out, UpLeft, shift<UpLeft>(left & Rank7) & enemies);
        }
        Bitboard push = shift<Up>(pushers & Rank7) & empty;
        if constexpr (InCheck)
            push &= blocks;
        out = write_promotions<Captures, Quiets, Count>(out, Up, push);
    }

    if constexpr (Captures) {
        out = write_pawn_moves<STRIDE>(out, UpRight, shift<UpRight>(right & ~Rank7) & enemies);
        out = write_pawn_moves<STRIDE>(out, UpLeft, shift<UpLeft>(left & ~Rank7) & enemies);

        // The square is set only when some capture there is legal; with two
        // candidates each is tested.
        if (ep_square() != SQ_NONE) [[unlikely]] {
            Bitboard takers = PawnAttacks[Them][ep_square()] & pawns;
            while (takers) {
                const Square from = Square(pop_lsb(takers));
                if (ep_capture_legal_from(from, ep_square(), Us)) {
                    if constexpr (!Count)
                        *out = make_ep(from, ep_square());
                    ++out;
                }
            }
        }
    }
    return out;
}

// The king's `targets` the enemy does not attack with the king off the board.
template<Color Us>
Bitboard Board::safe_king_targets(Bitboard targets, const Bitboard* danger) const noexcept {
    constexpr Color Them = Us == WHITE ? BLACK : WHITE;
    if (danger)
        return targets & ~*danger;
    const Bitboard pawns = piece_bb(Them, PAWN);
    targets &= ~(KingAttacks[king_square(Them)]
                 | (Them == WHITE ? shift<NORTH_EAST>(pawns) | shift<NORTH_WEST>(pawns)
                                  : shift<SOUTH_EAST>(pawns) | shift<SOUTH_WEST>(pawns)));
    const Bitboard occ = all_pieces() ^ sq_bb(king_square(Us));
    Bitboard safe = targets;
    while (targets) {
        const Square to = Square(pop_lsb(targets));
        if (is_attacked_by(to, occ, Them))
            safe ^= sq_bb(to);
    }
    return safe;
}

template<Color Us, bool Count>
Move* Board::generate_castling(Move* out, const Bitboard* danger) const noexcept {
    constexpr int    Shift = Us == WHITE ? 0 : 56;
    constexpr Square Home  = Us == WHITE ? E1 : E8;
    struct Side { int right; Bitboard empty, safe; Square to; };
    if (!(castling() & (Us == WHITE ? WK_CASTLE | WQ_CASTLE : BK_CASTLE | BQ_CASTLE)))
        return out;
    constexpr Side SIDES[2] = {
        {Us == WHITE ? WK_CASTLE : BK_CASTLE, 0x60ULL << Shift, 0x60ULL << Shift, Us == WHITE ? G1 : G8},
        {Us == WHITE ? WQ_CASTLE : BQ_CASTLE, 0x0EULL << Shift, 0x0CULL << Shift, Us == WHITE ? C1 : C8}};
    for (const Side& side : SIDES)
        if ((castling() & side.right) && !(all_pieces() & side.empty)
            && safe_king_targets<Us>(side.safe, danger) == side.safe) {
            if constexpr (!Count)
                *out = make_castling(Home, side.to);
            ++out;
        }
    return out;
}

// Calls fn(square, squares it may go to, our own included) for each knight,
// bishop, rook and queen that can move, in the order of the lists.
template<Color Us, class Fn>
[[gnu::always_inline]] inline void Board::each_piece(Bitboard pinned, Fn&& fn) const noexcept {
    const Bitboard occ = all_pieces();
    for (Bitboard bb = piece_bb(Us, KNIGHT) & ~pinned; bb;) {
        const Square from = Square(pop_lsb(bb));
        fn(from, KnightAttacks[from]);
    }
    const auto sliders = [&](PieceType pt, auto attacks) {
        const Bitboard ours = piece_bb(Us, pt);
        for (Bitboard bb = ours & ~pinned; bb;) {
            const Square from = Square(pop_lsb(bb));
            fn(from, attacks(from, occ));
        }
        for (Bitboard bb = ours & pinned; bb;) {
            const Square from = Square(pop_lsb(bb));
            fn(from, attacks(from, occ) & BB_LINE[king_square(Us)][from]);
        }
    };
    sliders(BISHOP, bishop_attacks);
    sliders(ROOK, rook_attacks);
    sliders(QUEEN, queen_attacks);
}

// One stage, or in check both together.
template<Color Us, bool Captures, bool Quiets, bool InCheck, bool Count>
Move* Board::generate(Move* out, const Bitboard* danger) const noexcept {
    constexpr int  STRIDE = STRIDE_FOR<Quiets, Count>;
    const Square   k      = king_square(Us);
    const Bitboard stage  = Captures && Quiets ? ~by_color_[Us] : Captures ? by_color_[~Us] : ~all_pieces();

    // Two checks leave only the king a move.
    if (!InCheck || !more_than_one(checking_pieces())) {
        const Bitboard pinned  = blockers(Us) & by_color_[Us];
        const Bitboard blocks  = InCheck ? BB_BETWEEN[k][lsb(checking_pieces())] : 0;
        const Bitboard targets = InCheck ? stage & (blocks | checking_pieces()) : stage;
        out = generate_pawns<Us, Captures, Quiets, InCheck, Count>(out, pinned, blocks);
        each_piece<Us>(pinned, [&](Square from, Bitboard reach) {
            out = write_moves<STRIDE>(out, from, reach & targets);
        });
    }

    if (const Bitboard steps = KingAttacks[k] & stage)
        out = write_moves<STRIDE>(out, k, safe_king_targets<Us>(steps, danger));
    if constexpr (Quiets && !InCheck)
        out = generate_castling<Us, Count>(out, danger);
    return out;
}

// The capture stage and then the quiet stage, out of check, each piece's
// reach found once.
template<Color Us>
Move* Board::generate_both(Move* out) const noexcept {
    const Square   k      = king_square(Us);
    const Bitboard pinned = blockers(Us) & by_color_[Us];
    const Bitboard theirs = by_color_[~Us], empty = ~all_pieces();
    struct { Square from; Bitboard quiets; } held[16];   // set_fen takes at most 15 men beside a king
    int n = 0;

    out = generate_pawns<Us, true, false, false, false>(out, pinned, 0);
    each_piece<Us>(pinned, [&](Square from, Bitboard reach) {
        out = write_moves<CAPTURE_STRIDE>(out, from, reach & theirs);
        held[n++] = {from, reach & empty};
    });
    const Bitboard steps = safe_king_targets<Us>(KingAttacks[k] & ~by_color_[Us], nullptr);
    out = write_moves<CAPTURE_STRIDE>(out, k, steps & theirs);

    out = generate_pawns<Us, false, true, false, false>(out, pinned, 0);
    for (int i = 0; i < n; ++i)
        out = write_moves<QUIET_STRIDE>(out, held[i].from, held[i].quiets);
    out = write_moves<QUIET_STRIDE>(out, k, steps & empty);
    return generate_castling<Us, false>(out, nullptr);
}

void Board::gen_legal_captures(MoveList& list) const noexcept {
    Move* const out = list.end();
    Move* const end =
        is_in_check() ? turn() == WHITE ? generate<WHITE, true, false, true, false>(out, nullptr)
                                        : generate<BLACK, true, false, true, false>(out, nullptr)
                      : turn() == WHITE ? generate<WHITE, true, false, false, false>(out, nullptr)
                                        : generate<BLACK, true, false, false, false>(out, nullptr);
    list.count = int(end - list.moves);
}

void Board::gen_legal_quiets(MoveList& list, const Bitboard* danger) const noexcept {
    Move* const out = list.end();
    Move* const end =
        is_in_check() ? turn() == WHITE ? generate<WHITE, false, true, true, false>(out, danger)
                                        : generate<BLACK, false, true, true, false>(out, danger)
                      : turn() == WHITE ? generate<WHITE, false, true, false, false>(out, danger)
                                        : generate<BLACK, false, true, false, false>(out, danger);
    list.count = int(end - list.moves);
}

void Board::gen_legal(MoveList& list) const noexcept {
    Move* const out = list.end();
    Move* const end = is_in_check() ? turn() == WHITE ? generate<WHITE, true, true, true, false>(out, nullptr)
                                                      : generate<BLACK, true, true, true, false>(out, nullptr)
                                    : turn() == WHITE ? generate_both<WHITE>(out) : generate_both<BLACK>(out);
    list.count = int(end - list.moves);
}

int Board::count_legal() const noexcept {
    MoveList list;   // marks the places; no move is written
    Move* const out = list.moves;
    Move* const end = is_in_check() ? turn() == WHITE ? generate<WHITE, true, true, true, true>(out, nullptr)
                                                      : generate<BLACK, true, true, true, true>(out, nullptr)
                                    : turn() == WHITE ? generate<WHITE, true, true, false, true>(out, nullptr)
                                                      : generate<BLACK, true, true, false, true>(out, nullptr);
    return int(end - out);
}
