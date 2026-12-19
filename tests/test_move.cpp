// The 16-bit move: every field of every move reads back, distinct moves have
// distinct codes, and the UCI text names the move.

#include "move.h"
#include "types.h"
#include "test_harness.h"

#include <string>
#include <vector>

static void test_fields_round_trip() {
    begin_section("every move reads back, through the table's word too");
    std::vector<bool> seen(1 << 16);
    int wrong = 0, repeated = 0;
    const auto check = [&](Move m, int from, int to, MoveType type) {
        wrong += from_sq(m) != from || to_sq(m) != to || move_type(m) != type || move_from_tt(move_to_tt(m)) != m;
        repeated += seen[m];
        seen[m] = true;
    };
    for (int from = 0; from < SQUARE_NB; ++from)
        for (int to = 0; to < SQUARE_NB; ++to) {
            if (from == to)
                continue;
            check(make_move(Square(from), Square(to)), from, to, NORMAL);
            check(make_castling(Square(from), Square(to)), from, to, CASTLING);
            check(make_ep(Square(from), Square(to)), from, to, EN_PASSANT);
            for (PieceType pt : {KNIGHT, BISHOP, ROOK, QUEEN}) {
                const Move m = make_promotion(Square(from), Square(to), pt);
                check(m, from, to, PROMOTION);
                wrong += promo_type(m) != pt;
            }
        }
    EXPECT_EQ(wrong, 0);
    EXPECT_EQ(repeated, 0);
    EXPECT(!seen[MOVE_NONE] && !seen[MOVE_NULL] && MOVE_NONE != MOVE_NULL);
    end_section();
}

static void test_uci_text() {
    begin_section("UCI text");
    EXPECT_STR(move_to_uci(MOVE_NONE), "0000");
    EXPECT_STR(move_to_uci(make_move(E2, E4)), "e2e4");
    EXPECT_STR(move_to_uci(make_move(H1, A8)), "h1a8");
    EXPECT_STR(move_to_uci(make_castling(E8, C8)), "e8c8");
    EXPECT_STR(move_to_uci(make_ep(E4, D3)), "e4d3");
    EXPECT_STR(move_to_uci(make_promotion(A7, A8, KNIGHT)), "a7a8n");
    EXPECT_STR(move_to_uci(make_promotion(A7, B8, BISHOP)), "a7b8b");
    EXPECT_STR(move_to_uci(make_promotion(H2, H1, ROOK)), "h2h1r");
    EXPECT_STR(move_to_uci(make_promotion(H2, G1, QUEEN)), "h2g1q");
    end_section();
}

int main() {
    test_fields_round_trip();
    test_uci_text();
    return harness_summary();
}
