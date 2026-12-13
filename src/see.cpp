// The static exchange test.
//
// Its values are the exchange's own, and a side takes back only with pieces
// its pins allow, read on the board as the exchange has left it: a piece is
// pinned when it alone stands between its king and an enemy slider still in
// the exchange, and may then capture only along that line. The king takes
// last, and only a square nothing defends.

#include "board.h"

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
    const auto promotion_gain = [&](Color c) { return takers_of(c) & by_type_[PAWN] ? SEE_VALUE[QUEEN] - SEE_VALUE[PAWN] : 0; };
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
            swap = SEE_VALUE[pt] - swap;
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

template bool Board::see_exchange<false>(Square, Bitboard, int) const noexcept;
template bool Board::see_exchange<true>(Square, Bitboard, int) const noexcept;
