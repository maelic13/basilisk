// The board's contracts on chosen positions: rule 50 against mate, legal en
// passant in the key, history growth, snapshots, FEN validation, move
// legality, draws, and the exchange value of quiet moves. Move generation,
// make and unmake are covered by test_board_v2 and test_invariants.

#include "board.h"
#include "attacks.h"
#include "bitboard.h"
#include "zobrist.h"
#include "movegen_oracle.h"
#include "test_harness.h"

#include <algorithm>
#include <climits>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <random>
#include <string>
#include <vector>

template<typename T> concept PublicPieces = requires { &T::pieces; };
template<typename T> concept PublicOccupancy = requires { &T::occupancy; };
template<typename T> concept PublicAllOccupancy = requires { &T::all_occ; };
template<typename T> concept PublicMailbox = requires { &T::board_sq; };
template<typename T> concept PublicPositionKey = requires { &T::hash; };
template<typename T> concept PublicPawnKey = requires { &T::pawn_key; };
template<typename T> concept PublicKingSquares = requires { &T::king_sq; };
template<typename T> concept PublicCheckers = requires { &T::checkers; };
template<typename T> concept PublicHistory = requires { &T::history; };

static_assert(!PublicPieces<Board>);
static_assert(!PublicOccupancy<Board>);
static_assert(!PublicAllOccupancy<Board>);
static_assert(!PublicMailbox<Board>);
static_assert(!PublicPositionKey<Board>);
static_assert(!PublicPawnKey<Board>);
static_assert(!PublicKingSquares<Board>);
static_assert(!PublicCheckers<Board>);
static_assert(!PublicHistory<Board>);

// ---- Board helpers ---------------------------------------------------------

static bool boards_equal(const Board& a, const Board& b) {
    for (int c = 0; c < NCOLORS; c++)
        for (int pt = 0; pt < PIECE_TYPE_NB; pt++)
            if (a.piece_bb(c, pt) != b.piece_bb(c, pt)) return false;
    for (int c = 0; c < NCOLORS; c++)
        if (a.occupancy_bb(c) != b.occupancy_bb(c)) return false;
    if (a.all_pieces() != b.all_pieces()) return false;
    for (int s = 0; s < SQUARE_NB; s++)
        if (a.piece_on(s) != b.piece_on(s)) return false;
    return a.turn()    == b.turn()
        && a.ep_square()           == b.ep_square()
        && a.castling() == b.castling()
        && a.rule50_count()  == b.rule50_count()
        && a.plies_since_null() == b.plies_since_null()
        && a.fullmove() == b.fullmove()
        && a.history_size()         == b.history_size()
        && a.position_key()            == b.position_key()
        && a.pawn_key_value()        == b.pawn_key_value()
        && a.minor_key_value()       == b.minor_key_value()
        && a.nonpawn_key_value(WHITE) == b.nonpawn_key_value(WHITE)
        && a.nonpawn_key_value(BLACK) == b.nonpawn_key_value(BLACK)
        && a.king_square(WHITE)  == b.king_square(WHITE)
        && a.king_square(BLACK)  == b.king_square(BLACK);
}

static void test_position_snapshot() {
    Board original;
    EXPECT(original.try_set_fen(
        "r3k2r/ppp2ppp/2n1bn2/3qp3/3P4/2N1BN2/PPP1QPPP/R3K2R b KQkq - 37 19").has_value());
    const auto snapshot = original.snapshot_position();

    Board restored;
    restored.make_move(::make_move(G1, F3));
    EXPECT(restored.history_size() == 1);
    restored.restore_position(snapshot);

    EXPECT(restored.history_size() == 0);
    EXPECT(restored.assert_ok());
    EXPECT(boards_equal(restored, original));
    EXPECT_STR(restored.get_fen(), original.get_fen());

    // The clock came along but not the positions behind it: the repetition
    // tests stop at the root.
    EXPECT(!restored.is_repetition(0) && !restored.upcoming_repetition(0) && !restored.is_draw());

    // Nor did the move that led there: a restored position is a fresh root.
    original.make_move(::make_move(D5, E4));
    original.make_move(::make_move(C3, E4));
    EXPECT(original.captured_piece() == B_QUEEN);
    restored.restore_position(original.snapshot_position());
    EXPECT(restored.captured_piece() == NO_PIECE);
}

// ---- FEN round-trip --------------------------------------------------------

static void test_fen_validation() {
    Board b;
    const std::string original = b.get_fen();

    auto expect_invalid_preserves = [&](const char* label, const char* fen,
                                        bool strict = false) {
        begin_section(label);
        auto r = b.try_set_fen(fen, strict);
        EXPECT(!r);
        EXPECT(!r.error_or("").empty());
        EXPECT_STR(b.get_fen(), original);
        end_section();
    };

    begin_section("invalid FEN rejected without changing board");
    auto r0 = b.try_set_fen("8/8/8/8/8/8/8/8 w - - 0 1");
    EXPECT(!r0);
    EXPECT(!r0.error_or("").empty());
    EXPECT_STR(b.get_fen(), original);
    end_section();

    expect_invalid_preserves("malformed board rejected",
                             "9/8/8/8/8/8/8/4K2k w - - 0 1");

    expect_invalid_preserves("missing FEN fields rejected",
                             "4k3/8/8/8/8/8/8/4K3 w -");

    expect_invalid_preserves("extra FEN fields rejected",
                             "4k3/8/8/8/8/8/8/4K3 w - - 0 1 trailing");

    expect_invalid_preserves("invalid side rejected",
                             "4k3/8/8/8/8/8/8/4K3 x - - 0 1");

    expect_invalid_preserves("invalid castling rights rejected",
                             "4k3/8/8/8/8/8/8/4K3 w A - 0 1");

    expect_invalid_preserves("invalid en-passant square rejected",
                             "4k3/8/8/8/8/8/8/4K3 w - e4 0 1");

    expect_invalid_preserves("negative halfmove rejected",
                             "4k3/8/8/8/8/8/8/4K3 w - - -1 1");

    expect_invalid_preserves("too many pawns rejected",
                             "4k3/PPPPPPPP/P7/8/8/8/8/4K3 w - - 0 1");

    expect_invalid_preserves("pawns on back rank rejected",
                             "4k3/8/8/8/8/8/8/P3K3 w - - 0 1");

    expect_invalid_preserves("king can be captured rejected",
                             "4k3/8/8/8/8/8/4R3/4K3 w - - 0 1",
                             true);

    // No legal move gives three checks at once (a discovered double check is
    // the maximum), so a triple check is an unreachable position.
    expect_invalid_preserves("triple check rejected",
                             "4k3/8/3N4/8/B7/8/8/K3R3 b - - 0 1",
                             true);

    begin_section("double check accepted");
    {
        Board dbl;
        EXPECT(dbl.try_set_fen("4k3/8/3N4/8/8/8/8/K3R3 b - - 0 1", true).has_value());
        EXPECT(dbl.is_in_check());
    }
    end_section();

    begin_section("fullmove zero tolerated");
    // (the e6 EP token has no legal capturer, so it normalizes to "-" -- 8.1c)
    const char* fen =
        "r1bqkb1r/pppn1ppp/3p1n2/4p1B1/3PP3/2N5/PPP2PPP/R2QKBNR w KQkq e6 0 0";
    EXPECT(b.try_set_fen(fen).has_value());
    EXPECT_STR(b.get_fen(),
        "r1bqkb1r/pppn1ppp/3p1n2/4p1B1/3PP3/2N5/PPP2PPP/R2QKBNR w KQkq - 0 0");
    end_section();

    begin_section("en passant dropped beside the enemy king");
    // No capture is legal while the kings touch, a position only an
    // unvalidated FEN can give.
    EXPECT(b.try_set_fen("8/8/8/3pP3/8/8/4k3/4K3 w - d6 0 1").has_value());
    EXPECT_EQ(b.ep_square(), SQ_NONE);
    end_section();

    begin_section("castling rights sanitized for missing rooks");
    EXPECT(b.try_set_fen("4k3/8/8/8/8/8/8/R3K3 w KQkq - 0 1").has_value());
    EXPECT_EQ(b.castling(), WQ_CASTLE);
    EXPECT_STR(b.get_fen(), "4k3/8/8/8/8/8/8/R3K3 w Q - 0 1");
    end_section();
}

// ---- Strict move legality --------------------------------------------------

static bool generated_legal_contains(const Board& b, Move move) {
    MoveList legal;
    b.gen_legal(legal);
    for (Move candidate : legal)
        if (candidate == move)
            return true;
    return false;
}

static void expect_illegal_move(const char* fen, Move move) {
    Board b;
    b.set_fen(fen);
    EXPECT(!b.is_legal(move));
    EXPECT(!generated_legal_contains(b, move));
}

static void test_strict_move_legality() {
    begin_section("illegal king move onto own pawn is rejected");
    expect_illegal_move("8/8/8/8/5P2/4K3/8/7k w - - 0 1",
                        make_move(E3, F4));
    end_section();

    begin_section("impossible king move is rejected");
    expect_illegal_move("8/8/8/8/5P2/4K3/8/7k w - - 0 1",
                        make_move(E3, E8));
    end_section();

    begin_section("tournament PV king-own-pawn move is rejected");
    expect_illegal_move("2k5/pp3pp1/5n2/2P5/bPP2P2/P3K3/6Pp/3Q1B1R w - - 0 23",
                        make_move(E3, F4));
    end_section();

    begin_section("tournament PV repeated king-own-pawn move is rejected");
    expect_illegal_move("2k5/pp3pp1/5n2/2P5/1PP2P2/P2BK1p1/2b3PP/7R w - - 2 24",
                        make_move(E3, F4));
    end_section();

    begin_section("malformed castling target is rejected");
    expect_illegal_move("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1",
                        make_castling(E1, H1));
    end_section();
}

// ---- Draw detection --------------------------------------------------------

static void test_draw_detection() {
    Board b;

    begin_section("50-move rule: halfmove_clock = 100");
    b.set_fen("4k3/8/8/8/8/8/4P3/4K3 w - - 100 50");
    EXPECT(b.is_draw());
    end_section();

    begin_section("50-move rule: halfmove_clock = 99");
    b.set_fen("4k3/8/8/8/8/8/4P3/4K3 w - - 99 50");
    EXPECT(!b.is_draw());
    end_section();

    begin_section("twofold repetition detected");
    b.set_fen("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1");
    // Ng1-f3, Ng8-f6, Nf3-g1, Nf6-g8 returns to the starting position
    b.make_move(make_move(G1, F3));
    b.make_move(make_move(G8, F6));
    b.make_move(make_move(F3, G1));
    EXPECT(!b.is_draw()); // only 3 moves; not yet repeated
    b.make_move(make_move(F6, G8));
    EXPECT(b.is_draw());  // twofold
    end_section();

    // One occurrence counts strictly after the root; a return to the root
    // itself needs the root to have occurred before it.
    begin_section("search repetition: once after the root, twice at it");
    b.set_fen("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1");
    b.make_move(make_move(G1, F3));
    b.make_move(make_move(G8, F6));
    b.make_move(make_move(F3, G1));
    b.make_move(make_move(F6, G8));
    EXPECT(!b.is_repetition(0));
    EXPECT(!b.is_repetition(4));   // the repeated position is the root
    EXPECT(!b.is_draw(4));
    EXPECT(b.is_repetition(5));    // it lies after the root
    EXPECT(b.is_draw(5));
    b.make_move(make_move(G1, F3));
    b.make_move(make_move(G8, F6));
    b.make_move(make_move(F3, G1));
    b.make_move(make_move(F6, G8));
    EXPECT(b.is_repetition(4));    // the root had occurred once before it
    end_section();

    // The cuckoo test and the repetition test give one answer: a reversible
    // move to the position i plies back is a draw exactly when the child
    // scores it as one.
    begin_section("upcoming repetition agrees with the child's repetition");
    // Black to move, Nf6-g8 returns to the start, three plies back. At a
    // node 2, 3 or 4 plies from the root the start lies before the root, is
    // the root, or lies after it.
    for (int ply = 2; ply <= 4; ++ply) {
        Board c;
        c.set_fen("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1");
        c.make_move(make_move(G1, F3));
        c.make_move(make_move(G8, F6));
        c.make_move(make_move(F3, G1));
        const bool predicted = c.upcoming_repetition(ply);
        c.make_move(make_move(F6, G8));
        EXPECT_EQ(predicted, c.is_repetition(ply + 1));
    }
    end_section();

    // The knight goes out and back with a null move after each step, so the
    // same position stands four plies on, across two null moves.
    begin_section("a null move ends the repetition scan");
    b.set_fen("4k1n1/4p3/8/8/8/8/4P3/4K1N1 w - - 10 20");
    const Key before = b.position_key();
    b.make_move(make_move(G1, F3));
    b.make_null_move();
    b.make_move(make_move(F3, G1));
    b.make_null_move();
    EXPECT_EQ(b.position_key(), before);
    EXPECT(!b.is_repetition(10));
    end_section();

    // Bishops on squares of one colour cannot mate, however many and on
    // whichever side; one on the other colour can.
    begin_section("insufficient material: bishops of one square colour");
    for (const char* fen : {"8/8/8/4k3/8/8/2B5/K2B4 w - - 0 1", "8/3B4/8/4k3/8/8/2B5/K2B4 w - - 0 1",
                            "1b6/b7/8/8/4K3/8/8/k7 w - - 0 1", "1b6/8/8/8/4K3/8/7B/k7 w - - 0 1"}) {
        b.set_fen(fen);
        EXPECT(b.is_insufficient_material());
    }
    b.set_fen("8/8/8/4k3/8/8/3B4/K2B4 w - - 0 1");
    EXPECT(!b.is_insufficient_material());
    end_section();

    begin_section("castling counts toward the fifty-move rule");
    b.set_fen("4k3/p7/8/8/8/8/P7/R3K2R w KQ - 7 20");
    b.make_move(make_castling(E1, G1));
    EXPECT_EQ(b.rule50_count(), 8);
    end_section();

    begin_section("insufficient material: K vs K");
    b.set_fen("4k3/8/8/8/8/8/8/4K3 w - - 0 1");
    EXPECT(b.is_insufficient_material());
    end_section();

    begin_section("insufficient material: K+N vs K");
    b.set_fen("4k3/8/8/8/8/8/8/3NK3 w - - 0 1");
    EXPECT(b.is_insufficient_material());
    end_section();

    begin_section("insufficient material: K+B vs K");
    b.set_fen("4k3/8/8/8/8/8/8/3BK3 w - - 0 1");
    EXPECT(b.is_insufficient_material());
    end_section();

    begin_section("sufficient material: K+P vs K");
    b.set_fen("4k3/8/8/8/8/8/4P3/4K3 w - - 0 1");
    EXPECT(!b.is_insufficient_material());
    end_section();

    begin_section("sufficient material: K+R vs K");
    b.set_fen("4k3/8/8/8/8/8/8/3RK3 w - - 0 1");
    EXPECT(!b.is_insufficient_material());
    end_section();
}

// ---- SEE (Static Exchange Evaluation) --------------------------------------

// The exact exchange through legal moves, which see_ge is read against (below).
static int oracle_see(Board& b, Move m);

// ---- Checkmate comes before the fifty-move rule
// ------------------------------

static void test_rule50_mate_precedence() {
    // 1. Quiet mating move takes the clock from 99 to 100: the child is
    //    CHECKMATE, not a rule-50 draw.
    {
        Board b;
        b.set_fen("7k/5Q2/5K2/8/8/8/8/8 w - - 99 1");
        b.make_move(make_move(F7, G7));  // Qg7#
        begin_section("clock 99->100 quiet mate: not a draw");
        EXPECT(b.rule50_count() == 100);
        EXPECT(!b.is_draw(0));
        EXPECT(!b.is_draw());
        MoveList ml;
        b.gen_legal(ml);
        EXPECT(b.is_in_check() && ml.empty());  // checkmate
        end_section();
    }
    // 2. Checkmate position loaded directly at clock 100: still not a draw.
    {
        Board b;
        b.set_fen("7k/6Q1/5K2/8/8/8/8/8 b - - 100 1");
        begin_section("checkmate at clock 100: not a draw");
        EXPECT(!b.is_draw(0));
        EXPECT(!b.is_draw());
        end_section();
    }
    // 3. In check at clock 100 WITH a legal evasion: rule-50 draw stands.
    {
        Board b;
        b.set_fen("7k/8/5Q2/8/8/8/8/K7 b - - 100 1");
        begin_section("in check at 100 with evasion: draw");
        EXPECT(b.is_in_check());
        EXPECT(b.is_draw(0));
        end_section();
    }
    // 4. Not in check at clock 100: plain rule-50 draw.
    {
        Board b;
        b.set_fen("7k/8/5K2/8/8/8/8/6Q1 b - - 100 1");
        begin_section("quiet position at 100: draw");
        EXPECT(!b.is_in_check());
        EXPECT(b.is_draw(0));
        end_section();
    }
}

// ---- A null move does not advance the rule-50 clock
// ---------------------------

static void test_null_move_clock() {
    Board b;
    b.set_fen("4k3/8/8/8/8/8/4P3/4K3 w - - 57 1");
    begin_section("make_null_move keeps halfmove_clock");
    b.make_null_move();
    EXPECT(b.rule50_count() == 57);
    b.unmake_null_move();
    EXPECT(b.rule50_count() == 57);
    end_section();

    // Boundary regression: at clock 99 a null move must not create a
    // rule-50 draw in the child.
    Board c;
    c.set_fen("4k3/8/8/8/8/8/4P3/4K3 w - - 99 1");
    begin_section("null move at clock 99 does not manufacture a draw");
    c.make_null_move();
    EXPECT(c.rule50_count() == 99);
    EXPECT(!c.is_draw(1));
    c.unmake_null_move();
    end_section();
}

// ---- The key holds an en-passant square only when the capture is legal
// --------

static void test_legal_ep_hashing() {
    // Audit repro: after d2d4 the e4 pawn is pinned to its king by the e1
    // rook, so e4xd3 e.p. is illegal -- no EP square may be set or hashed.
    {
        Board b;
        b.set_fen("4k3/8/8/8/4p3/8/3P4/K3R3 w - - 0 1");
        b.make_move(make_move(D2, D4));
        begin_section("pinned EP capturer: ep square not set");
        EXPECT_EQ(b.ep_square(), SQ_NONE);
        end_section();

        // Hash identity: the position must equal its FEN twin without EP.
        Board twin;
        twin.set_fen("4k3/8/8/8/3Pp3/8/8/K3R3 b - - 0 1");
        begin_section("pinned EP: hash equals the no-EP twin");
        EXPECT_EQ(b.position_key(), twin.position_key());
        end_section();
    }
    // Same shape without the pin: the capture is legal, EP must be set.
    {
        Board b;
        b.set_fen("4k3/8/8/8/4p3/8/3P4/K7 w - - 0 1");
        b.make_move(make_move(D2, D4));
        begin_section("legal EP capturer: ep square set");
        EXPECT_EQ(b.ep_square(), D3);
        end_section();
    }
    // set_fen applies the same predicate: pinned-EP token is dropped.
    {
        Board b;
        b.set_fen("4k3/8/8/8/3Pp3/8/8/K3R3 b - d3 0 1");
        begin_section("set_fen drops a pinned EP token");
        EXPECT_EQ(b.ep_square(), SQ_NONE);
        end_section();
    }
}

// ---- The history grows with the game
// ------------------------------------------

static void test_history_growth_and_exact_unwind() {
    // A line longer than the stacks' first allocation grows them, more than
    // once here, and every ply still unwinds exactly.
    Board b;
    b.set_fen("4k3/8/8/8/8/8/4P3/4K3 w - - 0 1");
    const Key start_hash = b.position_key();

    begin_section("history grows past its first allocation and unwinds exactly");
    const int plies = 8 * static_cast<int>(b.history_capacity());
    for (int i = 0; i < plies; i++)
        b.make_null_move();
    EXPECT(b.history_size() == static_cast<size_t>(plies));
    for (int i = 0; i < plies; i++)
        b.unmake_null_move();
    EXPECT(b.history_size() == 0);
    EXPECT(b.position_key() == start_hash);
    EXPECT(b.assert_ok());
    b.set_fen("4k3/8/8/8/8/8/4P3/4K3 w - - 0 1");  // clean reset
    EXPECT(b.history_size() == 0);
    end_section();
}

// ---- Quiet moves' exchange value against a slow legal exchange
// ----------------

static constexpr int ORACLE_SEARCH_VALUES[PIECE_TYPE_NB] = {0, 100, 300, 300, 500, 900, 20000};
static const int* ORACLE_VALUES = ORACLE_SEARCH_VALUES;

// The value, for the side to move, of going on capturing on `to` with its
// least valuable legal attacker, or of stopping. It plays the moves, so pins,
// discovered checks and king safety are exact.
static int oracle_exchange(Board& b, Square to) {
    MoveList legal;
    b.gen_legal(legal);
    Move best = MOVE_NONE;
    int  best_attacker = INT_MAX;
    int  best_promo    = -1;
    for (Move m : legal) {
        if (to_sq(m) != to) continue;
        if (move_type(m) == CASTLING || move_type(m) == EN_PASSANT) continue;
        if (b.piece_on(to) == NO_PIECE) continue;          // captures only
        // 15.0.c: promotion recaptures are modelled. Among equal-value
        // attackers prefer the largest promotion -- queen dominates for a
        // material-only exchange.
        const int v  = ORACLE_VALUES[type_of(b.piece_on(from_sq(m)))];
        const int pg = move_type(m) == PROMOTION
                     ? ORACLE_VALUES[promo_type(m)] - ORACLE_VALUES[PAWN] : 0;
        if (v < best_attacker || (v == best_attacker && pg > best_promo)) {
            best_attacker = v; best_promo = pg; best = m;
        }
    }
    if (best == MOVE_NONE) return 0;
    const int gain = ORACLE_VALUES[type_of(b.piece_on(to))]
                   + (move_type(best) == PROMOTION
                      ? ORACLE_VALUES[promo_type(best)] - ORACLE_VALUES[PAWN] : 0);
    b.make_move(best);
    const int reply = oracle_exchange(b, to);
    b.unmake_move(best);
    return std::max(0, gain - reply);
}

static int oracle_see(Board& b, Move m) {
    int gain = 0;
    if (move_type(m) == EN_PASSANT) gain = ORACLE_VALUES[PAWN];
    else if (b.piece_on(to_sq(m)) != NO_PIECE) gain = ORACLE_VALUES[type_of(b.piece_on(to_sq(m)))];
    if (move_type(m) == PROMOTION)
        gain += ORACLE_VALUES[promo_type(m)] - ORACLE_VALUES[PAWN];
    b.make_move(m);
    const int reply = oracle_exchange(b, to_sq(m));
    b.unmake_move(m);
    return gain - reply;
}

static int see_ge_boundary(const Board& b, Move m) {
    // see_ge(m, t) is monotone non-increasing in t; return the largest true t.
    int lo = -30000, hi = 30000;
    while (lo < hi) {
        const int mid = lo + (hi - lo + 1) / 2;
        if (b.see_ge(m, mid)) lo = mid; else hi = mid - 1;
    }
    return lo;
}

// A quiet move's SEE is the exchange the opponent can start on its
// destination: never above 0, never below minus the mover's value. The
// engine's test does not model checks, so it differs from the legal exchange
// where the move discovers a check or legality removes an attacker; those
// cases are counted, and any other difference fails.
struct QuietSeeTally {
    int quiets = 0;
    int boundary_divergences = 0;
    int bound_failures = 0;
    int promotion_recaptures = 0;
    int discovered_checks = 0;
    int legality_filtered = 0;
    int unexplained = 0;
};

// Along the oracle's exchange on `to`, with the side to move about to
// capture: does legality ever remove one of its pseudo-attackers?
static bool exchange_legality_filters(Board& b, Square to, int depth) {
    if (depth > 32 || b.piece_on(to) == NO_PIECE)
        return false;
    const Bitboard attackers = b.attackers_to(to, b.all_pieces()) & b.occupancy_bb(b.turn());
    MoveList legal;
    b.gen_legal(legal);
    Bitboard legal_from = 0;
    Move least = MOVE_NONE;
    int least_value = INT_MAX;
    for (Move m : legal) {
        if (to_sq(m) != to || move_type(m) == CASTLING || move_type(m) == EN_PASSANT)
            continue;
        legal_from |= sq_bb(from_sq(m));
        const int v = ORACLE_VALUES[type_of(b.piece_on(from_sq(m)))];
        if (v < least_value) { least_value = v; least = m; }
    }
    if (attackers & ~legal_from)
        return true;
    if (least == MOVE_NONE)
        return false;
    b.make_move(least);
    const bool filtered = exchange_legality_filters(b, to, depth + 1);
    b.unmake_move(least);
    return filtered;
}

static void check_quiet_see(Board& b, QuietSeeTally& tally) {
    MoveList legal;
    b.gen_legal(legal);
    for (Move m : legal) {
        const bool quiet = move_type(m) != PROMOTION && move_type(m) != EN_PASSANT
                        && b.piece_on(to_sq(m)) == NO_PIECE;
        if (!quiet)
            continue;
        ++tally.quiets;
        // The most a quiet move can lose is the moved piece, and the queen's
        // surplus over a pawn when an enemy pawn takes it on a back rank and
        // promotes.
        const int mover = ORACLE_VALUES[type_of(b.piece_on(from_sq(m)))];
        const Square dest = to_sq(m);
        const bool promoting_recapture =
            (rank_of(dest) == RANK_1 || rank_of(dest) == RANK_8)
            && (PawnAttacks[b.turn()][dest] & b.piece_bb(~b.turn(), PAWN));
        const int worst = mover
                        + (promoting_recapture ? ORACLE_VALUES[QUEEN] - ORACLE_VALUES[PAWN] : 0);
        if (!b.see_ge(m, -worst) || b.see_ge(m, 1))
            ++tally.bound_failures;
        const int boundary = see_ge_boundary(b, m);
        const int truth = oracle_see(b, m);
        if (boundary == truth)
            continue;
        ++tally.boundary_divergences;
        const Square to = to_sq(m);
        const bool last_rank = rank_of(to) == RANK_1 || rank_of(to) == RANK_8;
        const bool pawn_attacked = (PawnAttacks[WHITE][to] & b.piece_bb(BLACK, PAWN))
                                || (PawnAttacks[BLACK][to] & b.piece_bb(WHITE, PAWN));
        b.make_move(m);
        const bool discovered = (b.checking_pieces() & ~sq_bb(to)) != 0;
        const bool filtered = exchange_legality_filters(b, to, 0);
        b.unmake_move(m);
        if (last_rank && pawn_attacked)
            ++tally.promotion_recaptures;
        else if (discovered)
            ++tally.discovered_checks;
        else if (filtered)
            ++tally.legality_filtered;
        else {
            ++tally.unexplained;
            std::fprintf(stderr, "  unexplained quiet SEE divergence: %s  %s  see_ge %d  oracle %d\n",
                         b.get_fen().c_str(), move_to_uci(m).c_str(), boundary, truth);
        }
    }
}

// The corpus's divergences by geometry (seed 0x5EE0F1E7, 400 walks, 10,768
// quiets, 9 divergences). Captures diverge in the same geometries.
static constexpr int PINNED_PROMOTION_RECAPTURES = 0;
static constexpr int PINNED_DISCOVERED_CHECKS = 2;
static constexpr int PINNED_LEGALITY_FILTERED = 7;

static void test_see_quiet_moves() {
    begin_section("quiet SEE: boundary == oracle, within [-mover, 0], on the SEE FENs");
    {
        const char* fens[] = {
            "4k3/8/8/3n4/4P3/8/8/4K3 w - - 0 1",
            "4k2r/6P1/8/8/8/8/8/4K3 w - - 0 1",
            "4k3/P7/8/8/8/8/8/4K3 w - - 0 1",
            "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1",
            // A queen stepping next to a pawn, a rook behind its own mover
            // (the X-ray through the mover's origin) and a pinned defender.
            "4k3/8/4p3/8/8/8/8/3QK3 w - - 0 1",
            "4k3/4r3/8/8/8/8/4R3/4K3 w - - 0 1",
            "4k3/8/2n5/8/2B5/8/8/2R1K3 b - - 0 1",
        };
        QuietSeeTally tally;
        for (const char* fen : fens) {
            Board b;
            b.set_fen(fen);
            check_quiet_see(b, tally);
        }
        std::printf("%d quiets ", tally.quiets);
        EXPECT(tally.quiets > 50);
        EXPECT_EQ(tally.bound_failures, 0);
        EXPECT_EQ(tally.boundary_divergences, 0);
    }
    end_section();

    begin_section("quiet SEE: boundary == oracle on a fixed-seed random-walk corpus");
    {
        const char* seeds[] = {
            "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
            "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1",
            "r2q1rk1/pP1p2pp/Q4n2/bbp1p3/Np6/1B3NBn/pPPP1PPP/R3K2R b KQ - 0 1",
            "2rr3k/pp3pp1/1nnqbN1p/3pN3/2pP4/2P3Q1/PPB4P/R4RK1 w - - 0 1",
            "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1",
        };
        std::mt19937_64 rng(0x5EE0F1E7ULL);
        QuietSeeTally tally;
        int positions = 0;
        for (int w = 0; w < 400; ++w) {
            Board b;
            b.set_fen(seeds[w % 5]);
            const int plies = static_cast<int>(rng() % 30);
            for (int p = 0; p < plies; ++p) {
                MoveList legal;
                b.gen_legal(legal);
                if (legal.empty())
                    break;
                // Sorted, so that the corpus does not move with the
                // generator's order.
                std::sort(legal.begin(), legal.end());
                b.make_move(legal[static_cast<int>(rng() % static_cast<uint64_t>(legal.size()))]);
            }
            check_quiet_see(b, tally);
            ++positions;
        }
        std::printf("%d positions, %d quiets, %d diverge ", positions, tally.quiets,
                    tally.boundary_divergences);
        EXPECT(tally.quiets > 5000);
        EXPECT_EQ(tally.bound_failures, 0);
        EXPECT_EQ(tally.unexplained, 0);
        EXPECT_EQ(tally.promotion_recaptures, PINNED_PROMOTION_RECAPTURES);
        EXPECT_EQ(tally.discovered_checks, PINNED_DISCOVERED_CHECKS);
        EXPECT_EQ(tally.legality_filtered, PINNED_LEGALITY_FILTERED);
    }
    end_section();
}

int main() {
    init_bitboards();
    init_attacks();
    Zobrist::init();

    test_rule50_mate_precedence();
    test_null_move_clock();
    test_legal_ep_hashing();
    test_history_growth_and_exact_unwind();
    test_see_quiet_moves();
    test_position_snapshot();
    test_fen_validation();
    test_strict_move_legality();
    test_draw_detection();

    return harness_summary();
}
