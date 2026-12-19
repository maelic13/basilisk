// The evaluation on the positions of tests/fixtures/eval_positions.fen: colour
// symmetry of every recorded value, the bounds, the caches and the lazy exits.

#include "attacks.h"
#include "bench.h"
#include "bitboard.h"
#include "board.h"
#include "eval.h"
#include "move.h"
#include "wac.h"
#include "zobrist.h"
#include "colour_mirror.h"
#include "test_harness.h"

#include <cstring>
#include <fstream>
#include <functional>
#include <memory>
#include <random>
#include <span>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

#ifndef BASILISK_TEST_FIXTURE_DIR
#error "BASILISK_TEST_FIXTURE_DIR must name tests/fixtures"
#endif

namespace {

std::vector<std::string> load_positions() {
    const std::string path = std::string(BASILISK_TEST_FIXTURE_DIR) + "/eval_positions.fen";
    std::ifstream in(path);
    std::vector<std::string> rows;
    for (std::string line; std::getline(in, line);) {
        if (!line.empty() && line.back() == '\r')
            line.pop_back();
        if (!line.empty())
            rows.push_back(line);
    }
    if (rows.size() < 1000) {
        std::fprintf(stderr, "%zu positions in %s\n", rows.size(), path.c_str());
        std::exit(2);
    }
    return rows;
}

// A recorded field: its name, where the record holds it, and whether it is a
// White-view score (negated in the colour mirror) or a colourless quantity.
struct Field {
    const char* name;
    std::function<int(const EvalRebuildRecord&)> get;
    bool white_view;
};

const std::vector<Field>& recorded_fields() {
    static const std::vector<Field> fields = {
        {"psq_mg",       [](const EvalRebuildRecord& r) { return r.psq[0]; }, true},
        {"psq_eg",       [](const EvalRebuildRecord& r) { return r.psq[1]; }, true},
        {"imbalance_mg", [](const EvalRebuildRecord& r) { return r.imbalance[0]; }, true},
        {"imbalance_eg", [](const EvalRebuildRecord& r) { return r.imbalance[1]; }, true},
        {"ph",           [](const EvalRebuildRecord& r) { return r.ph; }, false},
        {"pawns_mg",     [](const EvalRebuildRecord& r) { return r.family[EVAL_FAMILY_PAWNS][0]; }, true},
        {"pawns_eg",     [](const EvalRebuildRecord& r) { return r.family[EVAL_FAMILY_PAWNS][1]; }, true},
        {"knights_mg", [](const EvalRebuildRecord& r) { return r.piece_type[0][0]; }, true},
        {"knights_eg", [](const EvalRebuildRecord& r) { return r.piece_type[0][1]; }, true},
        {"bishops_mg", [](const EvalRebuildRecord& r) { return r.piece_type[1][0]; }, true},
        {"bishops_eg", [](const EvalRebuildRecord& r) { return r.piece_type[1][1]; }, true},
        {"rooks_mg", [](const EvalRebuildRecord& r) { return r.piece_type[2][0]; }, true},
        {"rooks_eg", [](const EvalRebuildRecord& r) { return r.piece_type[2][1]; }, true},
        {"queens_mg", [](const EvalRebuildRecord& r) { return r.piece_type[3][0]; }, true},
        {"queens_eg", [](const EvalRebuildRecord& r) { return r.piece_type[3][1]; }, true},
        {"pieces_mg", [](const EvalRebuildRecord& r) { return r.family[EVAL_FAMILY_PIECES][0]; }, true},
        {"pieces_eg", [](const EvalRebuildRecord& r) { return r.family[EVAL_FAMILY_PIECES][1]; }, true},
        {"mobility_mg", [](const EvalRebuildRecord& r) { return r.family[EVAL_FAMILY_MOBILITY][0]; }, true},
        {"mobility_eg", [](const EvalRebuildRecord& r) { return r.family[EVAL_FAMILY_MOBILITY][1]; }, true},
        {"king_mg", [](const EvalRebuildRecord& r) { return r.family[EVAL_FAMILY_KING][0]; }, true},
        {"king_eg", [](const EvalRebuildRecord& r) { return r.family[EVAL_FAMILY_KING][1]; }, true},
        {"passed_mg", [](const EvalRebuildRecord& r) { return r.family[EVAL_FAMILY_PASSERS][0]; }, true},
        {"passed_eg", [](const EvalRebuildRecord& r) { return r.family[EVAL_FAMILY_PASSERS][1]; }, true},
        {"threats_mg", [](const EvalRebuildRecord& r) { return r.family[EVAL_FAMILY_THREATS][0]; }, true},
        {"threats_eg", [](const EvalRebuildRecord& r) { return r.family[EVAL_FAMILY_THREATS][1]; }, true},
        {"space_mg", [](const EvalRebuildRecord& r) { return r.family[EVAL_FAMILY_SPACE][0]; }, true},
        {"space_eg", [](const EvalRebuildRecord& r) { return r.family[EVAL_FAMILY_SPACE][1]; }, true},
        {"lazy",          [](const EvalRebuildRecord& r) { return r.lazy; }, false},
        {"complexity_mg", [](const EvalRebuildRecord& r) { return r.complexity[0]; }, true},
        {"complexity_eg", [](const EvalRebuildRecord& r) { return r.complexity[1]; }, true},
        {"adjusted_mg",   [](const EvalRebuildRecord& r) { return r.adjusted[0]; }, true},
        {"adjusted_eg",   [](const EvalRebuildRecord& r) { return r.adjusted[1]; }, true},
        {"generalsf",     [](const EvalRebuildRecord& r) { return r.general_sf; }, false},
        {"sf",            [](const EvalRebuildRecord& r) { return r.sf; }, false},
        {"v",             [](const EvalRebuildRecord& r) { return r.v; }, true},
    };
    return fields;
}

Board board_of(const std::string& fen) {
    Board b;
    b.set_fen(fen);
    return b;
}

// Whether the mirror's field is the original's, negated for a White-view
// score. Where the adjusted endgame half is 0 the strong side is Black for
// both colours, so the factors may differ; they scale
// nothing there, and the value is compared regardless.
bool mirrors(const Field& f, const EvalRebuildRecord& a, const EvalRebuildRecord& m) {
    const std::string name = f.name;
    if (a.adjusted[1] == 0 && (name == "generalsf" || name == "sf"))
        return true;
    return f.get(m) == (f.white_view ? -f.get(a) : f.get(a));
}

void test_colour_symmetry(const std::vector<std::string>& rows, Evaluator& ev) {
    begin_section("colour symmetry of every recorded field and the value");
    int differ = 0;
    for (const std::string& row : rows) {
        const std::string mirrored = mirror_fen(row);
        EvalRebuildRecord a, m;
        const int va = ev.rebuild_record(board_of(row), a);
        const int vm = ev.rebuild_record(board_of(mirrored), m);
        bool same = va == vm && a.verdict == m.verdict;
        for (const Field& f : recorded_fields())
            same &= mirrors(f, a, m);
        if (!same && ++differ <= 3) {
            std::fprintf(stderr, "\n    asymmetric: %s (value %d, mirror %d; adjusted eg %d):",
                         row.c_str(), va, vm, a.adjusted[1]);
            for (const Field& f : recorded_fields())
                if (!mirrors(f, a, m))
                    std::fprintf(stderr, " %s", f.name);
        }
    }
    EXPECT_EQ(differ, 0);
    end_section();
}

// A draw verdict is a 0: the search asks about a verdict only for a served 0
// (corrected_eval), so a verdict row must serve exactly that.
void test_verdict_is_zero(Evaluator& ev) {
    begin_section("a level pawnless draw serves 0 with its verdict");
    for (const char* fen : {"8/8/3k4/8/2b5/8/4B3/4K3 w - - 0 1", "8/8/3k4/8/2b5/8/4B3/4K3 b - - 0 1",
                            "8/8/3k4/8/2n5/8/4N3/4K3 w - - 0 1", "8/8/3k4/8/2n5/8/4N3/4K3 b - - 0 1"}) {
        const Board b = board_of(fen);
        EXPECT_EQ(ev.evaluate_undamped(b), 0);
        EXPECT(ev.draw_verdict(b));
    }
    end_section();
}

// A value past the known-win band is clamped inside it and counted. Eight
// queens against two pawns reach it, and so does the mirror.
void test_clamp(Evaluator& ev) {
    begin_section("a value past the known-win band serves KNOWN_WIN - 1, counted");
    struct Case { const char* fen; int sign; };
    for (const Case c : {Case{"k7/pp6/8/8/8/8/QQQQQQQ1/K6Q w - - 0 1", +1},
                         Case{"k7/pp6/8/8/8/8/QQQQQQQ1/K6Q b - - 0 1", -1},
                         Case{"k6q/qqqqqqq1/8/8/8/8/PP6/K7 b - - 0 1", +1},
                         Case{"k6q/qqqqqqq1/8/8/8/8/PP6/K7 w - - 0 1", -1}}) {
        const Board b = board_of(c.fen);
        EvalRebuildRecord rec;
        const int64_t before = ev.rebuild_clamps;
        const int served = ev.rebuild_record(b, rec);
        // The layer is silent and the drive is off at this phase, so the
        // unclamped value is the converted taper, past the band.
        EXPECT_EQ(rec.layer, 0);
        EXPECT_EQ(rec.drove, 0);
        EXPECT_EQ(rec.verdict, 0);
        EXPECT(std::abs(rec.v * EVAL_REBUILD_CONVERSION_S / 1024) >= KNOWN_WIN);
        EXPECT_EQ(served, c.sign * (KNOWN_WIN - 1));
        EXPECT_EQ(ev.evaluate_undamped(b), c.sign * (KNOWN_WIN - 1));
        // Only the Tune and Diag flavours count (DIAG_COUNT); each of the
        // two evaluations above clamps once.
        EXPECT_EQ(ev.rebuild_clamps - before, kDiagBuild ? 2 : 0);
    }
    end_section();
}

// ---- Carried from the accepted evaluation's suite -------------------------------
// The caches' purity and the lazy exits' semantics are rules, not values: they
// hold on the rebuilt arm unchanged.

struct Squares {
    Piece p[SQUARE_NB]{};
    Piece& operator[](int sq) { return p[sq]; }
    const Piece& operator[](int sq) const { return p[sq]; }
};

Squares squares_of(const Board& b) {
    Squares s{};
    for (int sq = 0; sq < SQUARE_NB; ++sq)
        s[sq] = b.piece_on(Square(sq));
    return s;
}

// A FEN without castling or en passant, so that every variant below is a
// position of its own placement only.
std::string fen_of(const Squares& s, Color stm) {
    static const char piece_chars[] = ".pnbrqk";
    std::string placement;
    for (int r = 7; r >= 0; --r) {
        int empty = 0;
        for (int f = 0; f < 8; ++f) {
            const Piece p = s[make_square(File(f), Rank(r))];
            if (p == NO_PIECE) { ++empty; continue; }
            if (empty) { placement += static_cast<char>('0' + empty); empty = 0; }
            char ch = piece_chars[type_of(p)];
            if (color_of(p) == WHITE) ch = static_cast<char>(ch - 'a' + 'A');
            placement += ch;
        }
        if (empty) placement += static_cast<char>('0' + empty);
        if (r > 0) placement += '/';
    }
    return placement + (stm == WHITE ? " w" : " b") + " - - 0 1";
}

// The bench and WAC positions, each also after four and eight seeded random
// plies, without castling or en passant.
std::vector<std::string> purity_sample() {
    std::vector<std::string> sources;
    for (std::string_view fen : bench_fens())
        sources.emplace_back(fen);
    for (const WacPosition& w : wac_positions())
        sources.push_back(w.fen);
    std::mt19937_64 rng(0xCAC4E5EEDull);
    std::vector<std::string> out;
    for (const std::string& start : sources) {
        Board b;
        b.set_fen(start);
        for (int ply = 0; ply <= 8; ++ply) {
            if (ply % 4 == 0)
                out.push_back(fen_of(squares_of(b), b.turn()));
            MoveList legal;
            b.gen_legal(legal);
            if (legal.size() == 0)
                break;
            b.make_move(legal[static_cast<int>(rng() % static_cast<uint64_t>(legal.size()))]);
        }
    }
    return out;
}

// Evaluates `first` and then `second` on one warm evaluator; true when the
// second reads as it does on an evaluator whose caches are empty.
bool warm_reads_fresh(Evaluator& warm, Evaluator& fresh, const std::string& first, const std::string& second) {
    Board a, b;
    a.set_fen(first);
    b.set_fen(second);
    warm.evaluate(a);
    const int w = warm.evaluate(b);
    fresh.clear_pawn_table();
    return w == fresh.evaluate(b);
}

void test_cache_purity() {
    const std::vector<std::string> sample = purity_sample();
    auto warm = std::make_unique<Evaluator>();
    auto fresh = std::make_unique<Evaluator>();

    // The pawn cache is a function of the pawns alone, and its shelter of the
    // king square and castling rights: the same pawns with the pieces removed,
    // or with the kings moved, must read the entry the full position left,
    // and the full position the entry they left.
    int pawn_pairs = 0, pawn_stale = 0;
    std::string pawn_first;
    for (const std::string& fen : sample) {
        Board b;
        b.set_fen(fen);
        const Squares full = squares_of(b);
        Squares bare{};
        Squares moved = full;
        for (int sq = 0; sq < SQUARE_NB; ++sq)
            if (type_of(full[sq]) == PAWN || type_of(full[sq]) == KING)
                bare[sq] = full[sq];
        for (Color c : {WHITE, BLACK}) {
            const Square k = b.king_square(c);
            for (int i = 0; i < SQUARE_NB; ++i) {
                const int sq = c == WHITE ? i : SQUARE_NB - 1 - i;
                if (moved[sq] == NO_PIECE) {
                    moved[sq] = moved[k];
                    moved[k] = NO_PIECE;
                    break;
                }
            }
        }
        for (const Squares* v : {&bare, &moved}) {
            const std::string variant = fen_of(*v, b.turn());
            Board check;
            if (!check.try_set_fen(variant, true) || check.is_in_check())
                continue;
            for (int order = 0; order < 2; ++order) {
                const bool ok = order == 0 ? warm_reads_fresh(*warm, *fresh, fen, variant)
                                           : warm_reads_fresh(*warm, *fresh, variant, fen);
                ++pawn_pairs;
                if (!ok && pawn_stale++ == 0)
                    pawn_first = fen + " / " + variant;
            }
        }
    }
    begin_section("pawn cache: a function of the pawns alone");
    if (pawn_stale)
        std::printf("    %d of %d pairs stale; first: %s\n", pawn_stale, pawn_pairs, pawn_first.c_str());
    EXPECT_EQ(pawn_stale, 0);
    EXPECT(pawn_pairs > 2000);
    end_section();

    // The imbalance cache is a function of the ten piece counts alone: the
    // file mirror keeps the counts and moves every piece; one piece fewer
    // changes a count and must miss.
    int imb_pairs = 0, imb_stale = 0;
    std::string imb_first;
    for (const std::string& fen : sample) {
        Board b;
        b.set_fen(fen);
        const Squares full = squares_of(b);
        Squares mirrored{};
        Squares fewer = full;
        for (int sq = 0; sq < SQUARE_NB; ++sq)
            mirrored[sq ^ 7] = full[sq];
        for (int sq = 0; sq < SQUARE_NB; ++sq)
            if (full[sq] != NO_PIECE && type_of(full[sq]) != KING) {
                fewer[sq] = NO_PIECE;
                break;
            }
        for (const Squares* v : {&mirrored, &fewer}) {
            const std::string variant = fen_of(*v, b.turn());
            for (int order = 0; order < 2; ++order) {
                const bool ok = order == 0 ? warm_reads_fresh(*warm, *fresh, fen, variant)
                                           : warm_reads_fresh(*warm, *fresh, variant, fen);
                ++imb_pairs;
                if (!ok && imb_stale++ == 0)
                    imb_first = fen + " / " + variant;
            }
        }
    }
    begin_section("imbalance cache: a function of the ten piece counts alone");
    if (imb_stale)
        std::printf("    %d of %d pairs stale; first: %s\n", imb_stale, imb_pairs, imb_first.c_str());
    EXPECT_EQ(imb_stale, 0);
    EXPECT(imb_pairs > 2000);
    end_section();
}

// The registry's groups by the stage that reads them: 0 before the first
// lazy exit (material, the tables, the imbalance, the pawn structure) and
// the tempo, which every path serves; 1 between the exits (pieces, mobility,
// king safety, passers); 2 after the second (threats and space).
int stage_of(const std::string& g) {
    static const char* const before_first[] = {
        "MgVal", "EgVal", "PstMgPawn", "PstMgKnight", "PstMgBishop", "PstMgRook", "PstMgQueen",
        "PstMgKing", "PstEgPawn", "PstEgKnight", "PstEgBishop", "PstEgRook", "PstEgQueen", "PstEgKing",
        "ImbOurs", "ImbTheirs", "DoubledMg", "DoubledEg", "IsolatedMg", "IsolatedEg", "BackwardMg",
        "BackwardEg", "WeakLeverMg", "WeakLeverEg", "WeakUnopposedMg", "WeakUnopposedEg",
        "BlockedPawnMg", "BlockedPawnEg", "ConnectedMg", "ConnectedEg", "Tempo"};
    static const char* const after_second[] = {
        "ThreatByMinorMg", "ThreatByMinorEg", "ThreatByRookMg", "ThreatByRookEg", "ThreatByKingMg",
        "ThreatByKingEg", "HangingMg", "HangingEg", "WeakQueenProtectionMg", "WeakQueenProtectionEg",
        "RestrictedPieceMg", "RestrictedPieceEg", "ThreatBySafePawnMg", "ThreatBySafePawnEg",
        "ThreatByPawnPushMg", "ThreatByPawnPushEg", "KnightOnQueenMg", "KnightOnQueenEg",
        "SliderOnQueenMg", "SliderOnQueenEg", "SpaceWeight"};
    for (const char* name : before_first)
        if (g == name)
            return 0;
    for (const char* name : after_second)
        if (g == name)
            return 2;
    return 1;
}

// The lazy exits: on the fixture's rows the rebuilt arm serves from its first
// or its second exit, no group after the exit moves the served score, and
// the groups before it do.
void test_lazy_exits(const std::vector<std::string>& rows) {
    auto ev = std::make_unique<Evaluator>();
    std::vector<Board> at_exit[3];
    for (const std::string& row : rows) {
        const Board b = board_of(row);
        EvalRebuildRecord rec;
        ev->rebuild_record(b, rec);
        if (rec.lazy && !rec.layer)  // the layer may override what any group gave
            at_exit[rec.lazy].push_back(b);
    }
    std::vector<int> base[3];
    for (int e = 1; e <= 2; ++e)
        for (const Board& b : at_exit[e])
            base[e].push_back(ev->evaluate_undamped(b));

    struct Group { std::string name; std::span<int> values; };
    std::vector<Group> groups;
#define X(name, member, len) groups.push_back({#name, eval_param_span(g_eval_params.member, (len))});
    EVAL_PARAM_LIST(X)
#undef X

    std::string leaked, missing;
    int served[3] = {}, moved[3] = {};
    for (const Group& g : groups) {
        const std::vector<int> saved(g.values.begin(), g.values.end());
        for (size_t i = 0; i < g.values.size(); ++i)
            g.values[i] += 40 + 3 * static_cast<int>(i);
        init_eval_tables();
        ev->clear_pawn_table();
        int changed[3] = {};
        for (int e = 1; e <= 2; ++e)
            for (size_t i = 0; i < at_exit[e].size(); ++i)
                changed[e] += ev->evaluate_undamped(at_exit[e][i]) != base[e][i];
        std::copy(saved.begin(), saved.end(), g.values.begin());
        init_eval_tables();
        ev->clear_pawn_table();

        const int stage = stage_of(g.name);
        for (int e = 1; e <= 2; ++e) {
            if (stage >= e) {
                if (changed[e])
                    leaked += " " + g.name + "@" + std::to_string(e) + "(" + std::to_string(changed[e]) + ")";
            } else {
                ++served[e];
                moved[e] += changed[e] != 0;
                if (!changed[e])
                    missing += " " + g.name + "@" + std::to_string(e);
            }
        }
    }

    begin_section("lazy exits: no group after an exit moves its served score");
    if (!leaked.empty())
        std::printf("    groups after an exit that moved one:%s\n", leaked.c_str());
    EXPECT(leaked.empty());
    EXPECT(at_exit[1].size() > 300);
    EXPECT(at_exit[2].size() > 300);
    end_section();

    begin_section("lazy exits: the groups before an exit move its score");
    std::printf("    exit 1: %d of %d groups moved %zu scores; exit 2: %d of %d moved %zu\n", moved[1],
                served[1], at_exit[1].size(), moved[2], served[2], at_exit[2].size());
    if (!missing.empty())
        std::printf("    groups that moved none:%s\n", missing.c_str());
    EXPECT(moved[1] * 10 >= served[1] * 9);
    EXPECT(moved[2] * 10 >= served[2] * 9);
    end_section();
}

} // namespace

// The board keeps its table sums under the generation it built them on. A
// board built before a rebake must be served the walk over the new tables,
// never its stale sums, and must read what a board built after it reads.
void test_kept_sums_rebake(Evaluator& ev) {
    begin_section("kept table sums are never served across a rebake");
    const std::vector<std::string> sample = purity_sample();
    std::vector<Board> before;
    std::vector<int> base;
    for (const std::string& fen : sample) {
        before.push_back(board_of(fen));
        base.push_back(ev.evaluate_undamped(before.back()));
    }
    const EvalParams saved = g_eval_params;
    for (int sq = 0; sq < SQUARE_NB; ++sq) {
        g_eval_params.pst_mg[KNIGHT - 1][sq] += 30;
        g_eval_params.pst_eg[ROOK - 1][sq] -= 20;
    }
    init_eval_tables(g_eval_params);
    ev.clear_pawn_table();
    int moved = 0;
    for (size_t i = 0; i < sample.size(); ++i) {
        const Board after = board_of(sample[i]);
        EXPECT(before[i].psq_generation() != after.psq_generation());
        const int stale = ev.evaluate_undamped(before[i]);
        EXPECT_EQ(stale, ev.evaluate_undamped(after));
        moved += stale != base[i];
    }
    // The rebake must move some values, or the check above proves nothing.
    EXPECT(moved > 0);
    g_eval_params = saved;
    init_eval_tables(g_eval_params);
    ev.clear_pawn_table();
    end_section();
}

// Every field of the material entry against its direct computation, from a
// fresh entry and from the warm table. Where the entry calls the endgame layer
// silent, the layer is run too.
void test_material_entry(const std::vector<std::string>& rows, Evaluator& ev) {
    begin_section("the material entry: every field is its direct computation");
    std::vector<std::string> fens = purity_sample();
    for (const std::string& row : rows)
        fens.push_back(row);
    int checked = 0, bad = 0, silent = 0, one_queen = 0, rooks = 0, bishops = 0;
    std::string first;
    ev.clear_pawn_table();
    for (const std::string& fen : fens) {
        const Board b = board_of(fen);
        for (int pass = 0; pass < 2; ++pass) {
            const char* what = ev.material_entry_mismatch(b);
            ++checked;
            if (what && bad++ == 0)
                first = fen + ": " + what;
            ev.evaluate_undamped(b);
        }
        const auto n = [&](Color c, PieceType pt) { return popcount(b.piece_bb(c, pt)); };
        const int minors_queens = n(WHITE, KNIGHT) + n(BLACK, KNIGHT) + n(WHITE, BISHOP)
                                + n(BLACK, BISHOP) + n(WHITE, QUEEN) + n(BLACK, QUEEN);
        silent += n(WHITE, PAWN) && n(BLACK, PAWN) && minors_queens;
        one_queen += n(WHITE, QUEEN) + n(BLACK, QUEEN) == 1;
        rooks += n(WHITE, ROOK) == 1 && n(BLACK, ROOK) == 1 && minors_queens == 0;
        bishops += n(WHITE, BISHOP) == 1 && n(BLACK, BISHOP) == 1 && n(WHITE, KNIGHT) + n(BLACK, KNIGHT)
                 + n(WHITE, ROOK) + n(BLACK, ROOK) + n(WHITE, QUEEN) + n(BLACK, QUEEN) == 0;
    }
    if (bad)
        std::printf("    %d of %d reads differ; first: %s\n", bad, checked, first.c_str());
    EXPECT_EQ(bad, 0);
    // The corpus must reach each branch the entry serves, or it proves little.
    EXPECT(silent > 3000);
    EXPECT(int(fens.size()) - silent > 1000);
    EXPECT(one_queen > 500);
    EXPECT(rooks > 200);
    EXPECT(bishops > 30);
    end_section();
    std::printf("    %d reads of %zu positions: %d silent, %d one queen, %d rook each, %d bishop each\n",
                checked, fens.size(), silent, one_queen, rooks, bishops);
}

int main() {
    init_bitboards();
    init_attacks();
    Zobrist::init();
    init_eval_tables();

    const std::vector<std::string> rows = load_positions();
    auto ev = std::make_unique<Evaluator>();
    test_colour_symmetry(rows, *ev);
    test_verdict_is_zero(*ev);
    test_clamp(*ev);

    test_cache_purity();
    test_kept_sums_rebake(*ev);
    test_material_entry(rows, *ev);
    test_lazy_exits(rows);

    return harness_summary();
}
