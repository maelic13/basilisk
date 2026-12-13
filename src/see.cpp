// The static exchange test.
//
// Its values are the exchange's own, and a side takes back only with pieces
// its pins allow, read on the board as the exchange has left it: a piece is
// pinned when it alone stands between its king and an enemy slider still in
// the exchange, and may then capture only along that line. The king takes
// last, and only a square nothing defends.

#include "board.h"

namespace {

constexpr int VALUE[PIECE_TYPE_NB] = {0, 100, 300, 300, 500, 900, 20000};
constexpr int PROMOTION_GAIN = VALUE[QUEEN] - VALUE[PAWN];

constexpr bool on_back_rank(Square s) { return rank_of(s) == RANK_1 || rank_of(s) == RANK_8; }

} // namespace

bool Board::see_ge(Move m, int threshold) const noexcept {
    DIAG_COUNT(++see_ge_calls_);
    const Square from = from_sq(m), to = to_sq(m);
    const PieceType mover = type_of(piece_on(from));

    // What the move wins at once. Nobody can take back a king that has moved,
    // and its castling wins nothing.
    int gain = VALUE[type_of(piece_on(to))] - threshold;
    Bitboard occ = (all_pieces() ^ sq_bb(from)) & ~sq_bb(to);
    PieceType stands = mover;
    if (move_type(m) != NORMAL) [[unlikely]] {
        if (move_type(m) == EN_PASSANT) {
            gain += VALUE[PAWN];
            occ ^= sq_bb(to - pawn_push(turn()));
        } else if (move_type(m) == PROMOTION) {
            stands = promo_type(m);
            gain += VALUE[stands] - VALUE[PAWN];
        }
    }
    if (gain < 0)
        return false;
    if (mover == KING)
        return true;

    // `swap` is what the side to take back stands to win by it. Losing the
    // piece on `to` costs a promotion as well when a pawn retakes on a back
    // rank, so the test cannot end here on one.
    const int swap = VALUE[stands] - gain;
    if (on_back_rank(to)) [[unlikely]]
        return see_exchange<true>(to, occ, swap);
    return swap <= 0 || see_exchange<false>(to, occ, swap);
}

// Of `men` of c, all attacking `to`, those free to take there. `snipers` are
// the enemy sliders on c's king's lines that are still in the exchange.
[[gnu::noinline]] static Bitboard unpinned(Bitboard men, Bitboard snipers, Square king, Square to, Bitboard occ) {
    while (snipers) {
        const Square sniper = Square(pop_lsb(snipers));
        const Bitboard between = BB_BETWEEN[king][sniper] & occ;
        if ((between & men) && !more_than_one(between) && !(BB_LINE[king][sniper] & sq_bb(to)))
            men ^= between;
    }
    return men;
}

template<bool BackRank>
bool Board::see_exchange(Square to, Bitboard occ, int swap) const noexcept {
    const Color us = turn();
    const Bitboard diagonal = pieces(BISHOP, QUEEN), straight = pieces(ROOK, QUEEN);
    Bitboard attackers = attackers_to(to, occ) & occ;
    if (!(attackers & by_color_[~us]))
        return true;

    // The sliders that could pin a side's pieces.
    const auto snipers_at = [&](Color c) {
        const Square k = king_square(c);
        return ((RookRays[k] & straight) | (BishopRays[k] & diagonal)) & by_color_[~c];
    };
    const Bitboard snipers[NCOLORS] = {snipers_at(WHITE), snipers_at(BLACK)};
    // c's attackers of the square, less those a pin holds back.
    const auto takers_of = [&](Color c) {
        const Bitboard men = attackers & by_color_[c], sn = snipers[c] & occ;
        return sn && (men & QueenRays[king_square(c)]) ? unpinned(men, sn, king_square(c), to, occ) : men;
    };
    // What c would gain on top by taking back with a pawn that promotes.
    const auto promotion_gain = [&](Color c) { return takers_of(c) & by_type_[PAWN] ? PROMOTION_GAIN : 0; };
    if constexpr (BackRank)
        if (swap + promotion_gain(~us) <= 0)
            return true;

    Color stm = us;
    int result = 1;
    while (true) {
        stm = ~stm;
        const Bitboard men = takers_of(stm);
        if (!men)
            break;
        result ^= 1;

        // The least valuable steps onto the square and opens the line it
        // stood on; a side that stays behind even so has lost the exchange.
        const auto step = [&](Bitboard takers, PieceType pt) {
            swap = VALUE[pt] - swap;
            if (!BackRank && swap < result)
                return false;
            occ ^= takers & (0 - takers);
            return true;
        };
        if (const Bitboard pawns = men & by_type_[PAWN]) {
            if (!step(pawns, PAWN))
                break;
            attackers |= bishop_attacks(to, occ) & diagonal;
        } else if (const Bitboard knights = men & by_type_[KNIGHT]) {
            if (!step(knights, KNIGHT))
                break;
        } else if (const Bitboard bishops = men & by_type_[BISHOP]) {
            if (!step(bishops, BISHOP))
                break;
            attackers |= bishop_attacks(to, occ) & diagonal;
        } else if (const Bitboard rooks = men & by_type_[ROOK]) {
            if (!step(rooks, ROOK))
                break;
            attackers |= rook_attacks(to, occ) & straight;
        } else if (const Bitboard queens = men & by_type_[QUEEN]) {
            if (!step(queens, QUEEN))
                break;
            attackers |= (bishop_attacks(to, occ) & diagonal) | (rook_attacks(to, occ) & straight);
        } else {
            // The king, if nothing defends the square.
            return (attackers & by_color_[~stm]) ? result ^ 1 : result;
        }
        attackers &= occ;
        if constexpr (BackRank)
            if (swap + promotion_gain(~stm) < result)
                break;
    }
    return result != 0;
}
