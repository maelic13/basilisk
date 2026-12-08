// The evaluation's tune options (src/eval_structure.h) in a Tune build: the
// wire proof, the caches, colour symmetry at moved values, and the
// invariants of the C.6.1 packet's Amendment 1 (A1.4). Built only with TUNE.

#include "attacks.h"
#include "bitboard.h"
#include "board.h"
#include "eval.h"
#include "zobrist.h"
#include "colour_mirror.h"
#include "test_harness.h"

#include <cctype>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <memory>
#include <random>
#include <sstream>
#include <string>
#include <vector>

#ifndef BASILISK_TUNE
#error "test_eval_tune needs a Tune build (BASILISK_TUNE)"
#endif

namespace {

// Positions that reach every coordinate: the tactical and differential suites
// (king danger, space, the lazy exits, the phase), the endgame suites, and
// constructed positions for the rare classes.
const char* const EXTRA_FENS[] = {
    "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
    "rnb1kbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 1",   // a queen up: a lazy exit
    "8/8/4b3/1P6/3B2k1/8/5K2/8 w - - 0 1",                             // OCB alone, a passer
    "r7/5k2/4b3/1P6/3B4/8/5K2/R7 w - - 0 1",                           // OCB with rooks
    "6k1/6p1/8/8/8/6P1/5P1K/r6R w - - 0 1",                            // rooks, one flank
    "4k3/8/8/2bn4/8/8/8/3QK3 b - - 0 1",                               // one queen against minors
    "4k3/2p5/8/2bn4/8/8/3P4/3QK3 b - - 0 1",                           // one queen, with pawns
    "4k3/8/8/2b5/8/8/8/3RK3 b - - 0 1",                                // pawnless, the low step
    "4k3/8/8/2r5/8/8/8/2BRK3 b - - 0 1",                               // pawnless, the high step
    "8/8/3k4/8/8/8/2r5/K6Q w - - 0 1",                                 // KQ-KR, the mate drive
    "8/8/2k5/8/8/5n2/8/K2RB3 w - - 0 1",                               // KRB-KN, the mate drive
    "8/5k2/8/3p4/3P4/8/5K2/8 w - - 0 1",                               // a pawn ending
    "8/1p3k2/8/3p4/3P4/8/1P3K2/8 w - - 0 1",                           // a pawn ending, both flanks
    // From corpus C's validation rows (Basilisk's own games): a sum in the band
    // the lazy npm divisor moves, and several bishop safe checks.
    "3qr1k1/Q4b2/P1p1p2p/4Rpp1/5P2/1P1P2P1/2P3KP/5R2 b - - 2 18",
    "8/8/2R3pp/5pk1/8/1B1Pb1P1/7r/4K3 w - - 1 29",
    "r3r3/pppb2k1/3p4/8/2P1p1N1/1P1nB2R/P1K1B3/3R4 w - - 0 15",
};

std::vector<std::string> load_positions() {
    std::vector<std::string> out;
    const std::string root = BASILISK_SOURCE_DIR;
    for (const char* rel : {"/src/wac.epd", "/tools/diag/suite_v2.epd", "/tests/endgames.epd",
                            "/tests/endgame_draws.epd"}) {
        std::ifstream in(root + rel);
        if (!in) {
            std::fprintf(stderr, "cannot read %s%s\n", root.c_str(), rel);
            std::exit(2);
        }
        std::string line;
        while (std::getline(in, line)) {
            if (line.empty() || line[0] == '#')
                continue;
            std::istringstream ss(line);
            std::string f[4];
            if (!(ss >> f[0] >> f[1] >> f[2] >> f[3]))
                continue;
            out.push_back(f[0] + " " + f[1] + " " + f[2] + " " + f[3] + " 0 1");
        }
    }
    for (const char* fen : EXTRA_FENS)
        out.emplace_back(fen);
    return out;
}

std::vector<Board> boards_of(const std::vector<std::string>& fens) {
    std::vector<Board> out(fens.size());
    for (size_t i = 0; i < fens.size(); ++i)
        if (auto r = out[i].try_set_fen(fens[i]); !r) {
            std::fprintf(stderr, "bad FEN: %s\n", fens[i].c_str());
            std::exit(2);
        }
    return out;
}

std::string lowered(const std::string& s) {
    std::string out = s;
    for (char& c : out)
        c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
    return out;
}

void set(const EvalTuneOption& o, int value) {
    if (!set_eval_tune_option(lowered(o.name), value)) {
        std::fprintf(stderr, "option %s not accepted\n", o.name.c_str());
        std::exit(2);
    }
}

void reset(const std::vector<EvalTuneOption>& options) {
    for (const EvalTuneOption& o : options)
        set(o, o.seed);
}

std::vector<int> served(Evaluator& ev, const std::vector<Board>& boards) {
    std::vector<int> out;
    out.reserve(boards.size());
    for (const Board& b : boards)
        out.push_back(ev.evaluate_undamped(b));
    return out;
}

// The option table is the source's: 30 structure coordinates, 23 knobs and the
// joint tune's two, each seed inside its range, and the queen's scale factor inside its int8_t
// at the range ends with ten minors (A1.4).
void test_table(const std::vector<EvalTuneOption>& options) {
    begin_section("option table: 55 options, seeds in range");
    EXPECT_EQ(options.size(), size_t(55));
    for (const EvalTuneOption& o : options)
        EXPECT(o.min <= o.seed && o.seed <= o.max);
    int base_max = 0, minor_max = 0;
    for (const EvalTuneOption& o : options) {
        if (o.name == "EvalSfQueenBase") base_max = o.max;
        if (o.name == "EvalSfQueenMinor") minor_max = o.max;
    }
    EXPECT((base_max + minor_max * 10) / 8 <= 127);
    end_section();
}

// Every option at each range end that differs from its seed changes some
// served score: a dead wire fails here, never in a read.
void test_wire(const std::vector<EvalTuneOption>& options, const std::vector<Board>& boards) {
    begin_section("wire: every range end moves a served score");
    auto ev = std::make_unique<Evaluator>();
    reset(options);
    const std::vector<int> seed = served(*ev, boards);
    for (const EvalTuneOption& o : options) {
        for (int end : {o.min, o.max}) {
            if (end == o.seed)
                continue;
            set(o, end);
            const bool moved = served(*ev, boards) != seed;
            if (!moved)
                std::fprintf(stderr, "  dead wire: %s at %d\n", o.name.c_str(), end);
            EXPECT(moved);
            set(o, o.seed);
        }
    }
    EXPECT(served(*ev, boards) == seed);
    end_section();
}

// A warm evaluator, its caches filled at the seed, serves what a fresh one
// serves once an option moves.
void test_caches(const std::vector<EvalTuneOption>& options, const std::vector<Board>& boards) {
    begin_section("caches: a warm evaluator after a change");
    auto warm = std::make_unique<Evaluator>();
    reset(options);
    (void)served(*warm, boards);
    for (const EvalTuneOption& o : options) {
        set(o, o.max);
        auto fresh = std::make_unique<Evaluator>();
        EXPECT(served(*warm, boards) == served(*fresh, boards));
        set(o, o.seed);
    }
    end_section();
}

// Colour symmetry at moved values: every coordinate enters both colours alike.
void test_symmetry(const std::vector<EvalTuneOption>& options, const std::vector<std::string>& fens) {
    begin_section("colour symmetry at random in-range values");
    std::mt19937 rng(69001);
    auto ev = std::make_unique<Evaluator>();
    for (int draw = 0; draw < 6; ++draw) {
        for (const EvalTuneOption& o : options)
            set(o, std::uniform_int_distribution<int>(o.min, o.max)(rng));
        for (const std::string& fen : fens) {
            Board b, m;
            b.set_fen(fen);
            m.set_fen(mirror_fen(fen.c_str()));
            const int a = ev->evaluate_undamped(b), c = ev->evaluate_undamped(m);
            if (a != c)
                std::fprintf(stderr, "  asymmetric (draw %d): %s  %d against %d\n", draw, fen.c_str(), a, c);
            EXPECT_EQ(a, c);
        }
    }
    reset(options);
    end_section();
}

// A1.4: at every range end and at three corners, a value that is neither an
// override nor a verdict stays below KNOWN_WIN, and an override or a verdict
// serves its seed value.
void check_invariants(Evaluator& ev, const std::vector<Board>& boards, const std::vector<int>& seed,
                      const std::vector<EvalRebuildRecord>& seed_rec, const char* where) {
    for (size_t i = 0; i < boards.size(); ++i) {
        EvalRebuildRecord rec;
        const int v = ev.rebuild_record(boards[i], rec);
        if (seed_rec[i].layer == 2 || seed_rec[i].verdict) {
            if (v != seed[i])
                std::fprintf(stderr, "  %s: an override or verdict moved: %d against %d\n", where, v, seed[i]);
            EXPECT_EQ(v, seed[i]);
        } else {
            if (std::abs(v) >= KNOWN_WIN)
                std::fprintf(stderr, "  %s: %d reaches KNOWN_WIN\n", where, v);
            EXPECT(std::abs(v) < KNOWN_WIN);
        }
    }
}

void test_invariants_at_ends(const std::vector<EvalTuneOption>& options, const std::vector<Board>& boards) {
    begin_section("A1.4 invariants at every range end and corner");
    auto ev = std::make_unique<Evaluator>();
    reset(options);
    std::vector<int> seed;
    std::vector<EvalRebuildRecord> seed_rec(boards.size());
    for (size_t i = 0; i < boards.size(); ++i)
        seed.push_back(ev->rebuild_record(boards[i], seed_rec[i]));
    for (const EvalTuneOption& o : options) {
        for (int end : {o.min, o.max}) {
            set(o, end);
            check_invariants(*ev, boards, seed, seed_rec, o.name.c_str());
            set(o, o.seed);
        }
    }
    for (int corner = 0; corner < 3; ++corner) {
        for (size_t k = 0; k < options.size(); ++k) {
            const EvalTuneOption& o = options[k];
            set(o, corner == 0 ? o.min : corner == 1 ? o.max : (k % 2 ? o.min : o.max));
        }
        check_invariants(*ev, boards, seed, seed_rec, corner == 0 ? "all low" : corner == 1 ? "all high" : "alternating");
    }
    reset(options);
    end_section();
}

} // namespace

int main() {
    init_bitboards();
    init_attacks();
    Zobrist::init();
    init_eval_tables();

    std::printf("Evaluation tune options\n");
    std::printf("%s\n", std::string(62, '=').c_str());

    const std::vector<EvalTuneOption> options = eval_tune_options();
    const std::vector<std::string> fens = load_positions();
    const std::vector<Board> boards = boards_of(fens);
    std::printf("%zu positions\n", boards.size());

    test_table(options);
    test_wire(options, boards);
    test_caches(options, boards);
    test_symmetry(options, fens);
    test_invariants_at_ends(options, boards);
    return harness_summary();
}
