/// The order of the generators' lists (src/movegen.cpp), which the picker's
/// ties and unsorted tail inherit, against an independent statement of it.
///
/// The expected list is the test oracle's pseudo-legal moves that is_legal
/// accepts, each given a sort key spelled out from the contract: the piece's
/// group, the free pieces before the pinned ones, then the squares. Pins are
/// found here by walking the king's lines. On random walks:
///
///   - captures, quiets and the full list are exactly the expected ones, in
///     and out of check, and so is the split of the promotions;
///   - the list a caller passes is appended to, not replaced;
///   - an attack map handed to the quiet stage changes nothing;
///   - count_legal() is the full list's length.

#include "attacks.h"
#include "bitboard.h"
#include "board.h"
#include "movegen_oracle.h"
#include "threats.h"
#include "zobrist.h"
#include "test_harness.h"

#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <random>
#include <tuple>
#include <vector>

// The pieces that alone stand between `us`'s king and an enemy slider, other
// enemy sliders on the line not counted.
static Bitboard shields(const Board& b, Color us) {
    static constexpr int STEPS[8][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}, {1, 1}, {1, -1}, {-1, 1}, {-1, -1}};
    Bitboard found = 0;
    for (int d = 0; d < 8; ++d) {
        Bitboard between = 0;
        for (int r = rank_of(b.king_square(us)) + STEPS[d][0], f = file_of(b.king_square(us)) + STEPS[d][1];
             r >= 0 && r < 8 && f >= 0 && f < 8; r += STEPS[d][0], f += STEPS[d][1]) {
            const Square s = make_square(File(f), Rank(r));
            const Piece p = b.piece_on(s);
            if (p == NO_PIECE)
                continue;
            const PieceType pt = type_of(p);
            if (color_of(p) != us && (pt == QUEEN || pt == (d < 4 ? ROOK : BISHOP))) {
                if (popcount(between) == 1)
                    found |= between;
            } else {
                between |= sq_bb(s);
            }
        }
    }
    return found;
}

using SortKey = std::tuple<int, int, int, int>;

static SortKey order_key(const Board& b, Bitboard pinned, Move m) {
    const Square from = from_sq(m), to = to_sq(m);
    const Color us = b.turn();
    const PieceType pt = type_of(b.piece_on(from));
    if (move_type(m) == CASTLING)
        return {50, to < from, 0, 0};
    if (pt == KING)
        return {40, to, 0, 0};
    if (pt != PAWN)
        return {10 + 2 * pt + ((pinned & sq_bb(from)) ? 1 : 0), from, to, 0};
    if (move_type(m) == EN_PASSANT)
        return {7, from, 0, 0};
    const int step = us == WHITE ? int(to) - int(from) : int(from) - int(to);
    const bool right = step == 9, left = step == 7;
    if (move_type(m) == PROMOTION)
        return {right ? 2 : left ? 3 : 4, to, QUEEN - promo_type(m), 0};
    return {step == 8 ? 0 : step == 16 ? 1 : right ? 5 : 6, to, 0, 0};
}

static bool in_capture_stage(const Board& b, Move m) {
    return b.piece_on(to_sq(m)) != NO_PIECE || move_type(m) == EN_PASSANT
        || (move_type(m) == PROMOTION && promo_type(m) == QUEEN);
}

static std::vector<Move> expected_list(const Board& b, bool captures, bool quiets) {
    std::vector<Move> pseudo, moves;
    test_oracle::gen_pseudo_legal(b, pseudo);
    for (Move m : pseudo)
        if (b.is_legal(m) && (in_capture_stage(b, m) ? captures : quiets))
            moves.push_back(m);
    const Bitboard pinned = shields(b, b.turn());
    std::sort(moves.begin(), moves.end(),
              [&](Move x, Move y) { return order_key(b, pinned, x) < order_key(b, pinned, y); });
    return moves;
}

static bool same(const MoveList& list, const std::vector<Move>& expected) {
    return std::equal(list.begin(), list.end(), expected.begin(), expected.end());
}

static void test_order() {
    static const char* const SEEDS[] = {
        "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
        "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1",
        "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1",
        "r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1",
        "rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8",
        "r3k2r/8/8/2pP4/8/8/1p4P1/R3K2R w KQkq c6 0 1",
        // Two pieces pinned, one of them on a line it may leave the king along.
        "4r1k1/8/8/b7/8/2B1Q3/4R3/4K3 w - - 0 1",
        // In check with a piece of ours behind the checker.
        "4r1k1/8/4R3/8/4r3/8/8/B3K2B w - - 0 1",
    };
    begin_section("captures, quiets and all moves come in the contract's order");
    std::mt19937_64 rng(0x0DDE5ULL);
    long positions = 0, checks = 0, pinned = 0, promotions = 0, en_passants = 0, castles = 0, wrong = 0;
    for (int walk = 0; walk < 4000; ++walk) {
        Board b;
        b.set_fen(SEEDS[std::size_t(walk) % std::size(SEEDS)]);
        for (int p = int(rng() % 60); p >= 0; --p) {
            MoveList captures, quiets, all, mapped;
            b.gen_legal_captures(captures);
            b.gen_legal_quiets(quiets);
            b.gen_legal(all);
            std::vector<Move> first = expected_list(b, true, false), second = expected_list(b, false, true);
            bool ok = same(captures, first) && same(quiets, second);
            if (b.is_in_check()) {
                ok = ok && same(all, expected_list(b, true, true));
            } else {
                std::vector<Move> both = first;
                both.insert(both.end(), second.begin(), second.end());
                ok = ok && same(all, both);
                const Threats threats = threats_against(b, b.turn());
                b.gen_legal_quiets(mapped, &threats.all);
                ok = ok && same(mapped, second);
            }
            ok = ok && b.count_legal() == all.size();
            MoveList appended;
            appended.push(MOVE_NULL);
            b.gen_legal_captures(appended);
            ok = ok && appended.size() == captures.size() + 1 && appended[0] == MOVE_NULL
              && std::equal(captures.begin(), captures.end(), appended.begin() + 1);
            if (!ok && wrong++ == 0)
                std::printf("\n    first: %s\n    ", b.get_fen().c_str());
            ++positions;
            checks += b.is_in_check();
            pinned += (shields(b, b.turn()) & b.occupancy_bb(b.turn())) != 0;
            for (Move m : all) {
                promotions += move_type(m) == PROMOTION;
                en_passants += move_type(m) == EN_PASSANT;
                castles += move_type(m) == CASTLING;
            }
            if (all.empty())
                break;
            b.make_move(all[int(rng() % std::uint64_t(all.size()))]);
        }
    }
    std::printf("%ld positions: %ld in check, %ld with a pin; %ld promotions, %ld en passant, %ld castles ",
                positions, checks, pinned, promotions, en_passants, castles);
    EXPECT_EQ(wrong, 0L);
    EXPECT(checks > 1000);
    EXPECT(pinned > 1000);
    EXPECT(promotions > 1000);
    EXPECT(en_passants > 100);
    EXPECT(castles > 1000);
    end_section();
}

int main() {
    init_bitboards();
    init_attacks();
    Zobrist::init();
    std::printf("\n=== test_move_order ===\n");
    test_order();
    return harness_summary();
}
