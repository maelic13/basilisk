// Endgame knowledge. By default: the signs and sizes of tests/endgames.epd,
// mates within a short horizon, the mating drives, KPK against the tables, and
// how many drawn endings look won.
// --conversion plays forced mates out from random positions. That measures
// strength, so CTest labels it `strength`.
// test_endgames tests/endgames.epd [--conversion]

#include "board.h"
#include "attacks.h"
#include "bitboard.h"
#include "eval.h"
#include "move.h"
#include "search.h"
#include "tt.h"
#include "zobrist.h"
#include "syzygy.h"
#include "syzygy_fixture.h"
#include "colour_mirror.h"
#include "test_harness.h"

#include <algorithm>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <memory>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

// ---- Tunables for the static-eval verdicts and the searches ----------------

static constexpr int DRAW_TOL    = 75;    // |cp| <= this counts as a draw
static constexpr int WIN_MIN     = 150;   // |cp| >= this counts as a clear win
static constexpr int MATE_DEPTH  = 18;    // fixed depth for mate recognition
// The conversion floors use a NODE limit, not a depth limit: a fixed depth
// conflated knowledge with search effort -- KBB-K scored 2/12 at depth 10 AND
// at depth 14, while converting 87% at this node count.
static constexpr int64_t CONV_NODES = 60000;
// `--nodes N` replays the floors at another budget (B-3's multi-budget read);
// the bounds are set at CONV_NODES, so another budget reports, it does not judge.
static int64_t conv_nodes = CONV_NODES;
// `--list` names every playout, one line each, for a grid's per-position read.
static bool conv_list = false;
static constexpr int MATE_BUDGET = 100;   // max plies to deliver mate

// White-perspective static eval.
static int eval_white(const std::string& fen) {
    Board b;
    b.set_fen(fen);
    Evaluator ev;
    int s = ev.evaluate(b);
    return (b.turn() == WHITE) ? s : -s;
}

// One cold search: a fresh table and searcher, so a position's result does
// not depend on what was searched before it.
static Move best_move(Board& b, int64_t node_cap) {
    TranspositionTable tt(8);
    std::atomic_bool stop{false};
    SearchLimits lim;
    lim.nodes = node_cap;
    auto searcher = std::make_unique<Searcher>(tt, stop);
    return searcher->search(b, lim).bestmove;
}

// Plays the position out, one cold search per move. Returns the ply count at
// which `winner` delivers checkmate, or -1 if no mate is reached within
// MATE_BUDGET. Every move played is legal by construction.
static int mate_playout_plies(const std::string& fen, Color winner, int64_t node_cap) {
    Board b;
    b.set_fen(fen);
    for (int ply = 0; ply < MATE_BUDGET; ply++) {
        MoveList ml;
        b.gen_legal(ml);
        if (ml.empty()) {
            // Terminal: checkmate only if the side to move is in check, and the
            // mated side must be the loser (opponent of the winner).
            if (b.is_in_check() && b.turn() == ~winner) return ply;
            return -1;  // stalemate or the wrong side mated — a false result
        }
        Move m = best_move(b, node_cap);
        if (m == MOVE_NONE)
            return -1;
        b.make_move(m);
    }
    return -1;
}

// Side-to-move-relative score of a fixed-depth search (for mate recognition).
static int search_score(const std::string& fen, int depth) {
    Board b;
    b.set_fen(fen);
    TranspositionTable tt(8);
    std::atomic_bool stop{false};
    SearchLimits lim;
    lim.depth = depth;
    auto searcher = std::make_unique<Searcher>(tt, stop);
    return searcher->search(b, lim).score;
}

// Positions a few moves from mate must return a mate score at a moderate
// depth; one of them stalemates if the winning move is missed.
static void test_near_mate_recognition() {
    struct Case { const char* fen; int max_mate_plies; const char* note; };
    static const Case CASES[] = {
        { "k7/7Q/2K5/8/8/8/8/8 w - - 0 1",     2, "KQK: finds mate-in-1 (Qb7#)" },
        { "k7/8/2K5/8/8/8/8/1Q6 w - - 0 1",    2, "KQK stalemate trap: mates, not stalemates" },
        { "k7/2K5/8/8/8/8/8/7R w - - 0 1",     2, "KRK: finds mate-in-1" },
        { "7k/8/6K1/8/8/8/8/R7 w - - 0 1",     2, "KRK: finds mate-in-1 (Ra8#)" },
        { "k7/2K5/8/3N4/4B3/8/8/8 w - - 0 1", 12, "KBNK: finds mate within a few moves" },
    };
    for (const Case& c : CASES) {
        begin_section(c.note);
        const int s = search_score(c.fen, MATE_DEPTH);
        EXPECT(s >= MATE_SCORE - c.max_mate_plies);
        end_section();
    }
}

// ---- EPD loading -----------------------------------------------------------

struct EpdEntry {
    std::string fen;
    std::string verdict;
};

static std::vector<EpdEntry> load_epd(const std::string& path) {
    std::vector<EpdEntry> out;
    std::ifstream in(path);
    if (!in) {
        std::fprintf(stderr, "FATAL: cannot open EPD file '%s'\n", path.c_str());
        return out;
    }
    std::string line;
    while (std::getline(in, line)) {
        if (line.empty() || line[0] == '#')
            continue;
        auto sep = line.find(';');
        if (sep == std::string::npos)
            continue;
        std::string fen = line.substr(0, sep);
        std::string verdict = line.substr(sep + 1);
        // trim
        auto trim = [](std::string& s) {
            size_t a = s.find_first_not_of(" \t\r\n");
            size_t b = s.find_last_not_of(" \t\r\n");
            if (a == std::string::npos) { s.clear(); return; }
            s = s.substr(a, b - a + 1);
        };
        trim(fen);
        trim(verdict);
        if (!fen.empty() && !verdict.empty())
            out.push_back({fen, verdict});
    }
    return out;
}

static void test_epd_verdicts(const std::vector<EpdEntry>& entries) {
    // Every FEN this suite ships must parse under strict validation: four
    // illegal positions (side not to move in check) once hid in this file.
    begin_section("every packaged EPD FEN is strictly legal");
    for (const auto& e : entries) {
        Board b;
        auto r = b.try_set_fen(e.fen, /*validate_legal_position=*/true);
        EXPECT(r.has_value());
        if (!r)
            std::fprintf(stderr, "  illegal packaged FEN: %s (%s)\n",
                         e.fen.c_str(), r.error().c_str());
    }
    end_section();

    for (const auto& e : entries) {
        std::string label = e.verdict + ": " + e.fen;
        begin_section(label.c_str());
        if (e.verdict == "draw") {
            EXPECT(std::abs(eval_white(e.fen)) <= DRAW_TOL);
        } else if (e.verdict == "win_w" || e.verdict == "mate_w") {
            // A forced mate is first of all a win the eval must see; whether
            // the search converts it is the conversion floors' question.
            EXPECT(eval_white(e.fen) >= WIN_MIN);
        } else if (e.verdict == "win_b" || e.verdict == "mate_b") {
            EXPECT(eval_white(e.fen) <= -WIN_MIN);
        } else {
            std::fprintf(stderr, "  FAIL: unknown verdict '%s'\n", e.verdict.c_str());
            EXPECT(false);
        }
        end_section();
    }
}

// Conversion of each forced-mate family from 24 random legal positions: the
// engine plays both sides, with a cold search per move. Each family holds a
// floor on conversions, a ceiling on the mean length, and a check that neither
// bound has gone stale after an improvement.
namespace {

// Fixed-seed LCG: the position set must be identical on every run so a failure
// is reproducible rather than a lottery.
struct Lcg {
    uint64_t s;
    explicit Lcg(uint64_t seed) : s(seed) {}
    uint32_t next() { s = s * 6364136223846793005ULL + 1442695040888963407ULL;
                      return uint32_t(s >> 33); }
    int below(int n) { return int(next() % uint32_t(n)); }
};

// A random legal position with `winner` holding `pieces`, the loser bare.
static bool random_family(Lcg& rng, std::string& out_fen, Color winner,
                          const std::vector<PieceType>& pieces) {
    for (int attempt = 0; attempt < 400; ++attempt) {
        int sq[4];
        const int need = 2 + int(pieces.size());
        bool clash = false;
        for (int i = 0; i < need; ++i) {
            sq[i] = rng.below(64);
            for (int j = 0; j < i; ++j) if (sq[j] == sq[i]) clash = true;
        }
        if (clash) continue;

        char grid[64];
        for (int i = 0; i < 64; ++i) grid[i] = 0;
        grid[sq[0]] = (winner == WHITE) ? 'K' : 'k';
        for (size_t i = 0; i < pieces.size(); ++i) {
            char c = "  NBRQ"[pieces[i]];
            grid[sq[1 + i]] = (winner == WHITE) ? c : char(c - 'A' + 'a');
        }
        grid[sq[need - 1]] = (winner == WHITE) ? 'k' : 'K';

        std::string fen;
        for (int r = 7; r >= 0; --r) {
            int run = 0;
            for (int f = 0; f < 8; ++f) {
                char c = grid[r * 8 + f];
                if (!c) { ++run; continue; }
                if (run) { fen += char('0' + run); run = 0; }
                fen += c;
            }
            if (run) fen += char('0' + run);
            if (r) fen += '/';
        }
        fen += (winner == WHITE) ? " w - - 0 1" : " b - - 0 1";

        // Two bishops on the SAME colour cannot force mate -- including such a
        // pair would measure the generator, not the engine.
        if (pieces.size() == 2 && pieces[0] == BISHOP && pieces[1] == BISHOP) {
            const int a = sq[1], c = sq[2];
            if (((a / 8 + a % 8) & 1) == ((c / 8 + c % 8) & 1)) continue;
        }
        Board probe;
        // Strict: a draw with the bare king in check, White to move, is not a
        // chess position (24 of the 96 once were; the harness played them).
        if (!probe.try_set_fen(fen, /*validate_legal_position=*/true)) continue;
        if (probe.is_in_check()) continue;      // side to move already in check
        MoveList ml; probe.gen_legal(ml);
        if (ml.empty()) continue;
        out_fen = fen;
        return true;
    }
    return false;
}

struct Family {
    const char* name;
    std::vector<PieceType> pieces;
    int floor_;              // conversions out of CONVERSION_SAMPLE
    double max_mean_plies;   // over the converted positions
};

constexpr int CONVERSION_SAMPLE = 24;
constexpr int STALE_FLOOR_HEADROOM = 2;
constexpr double STALE_PLIES_RATIO = 2.0 / 3.0;

// Floors from the lower count read, ceilings a quarter above the higher mean.
constexpr int FLOOR_KQ = 24, FLOOR_KR = 24, FLOOR_KBB = 23, FLOOR_KBN = 22;
constexpr double PLIES_KQ = 16.3, PLIES_KR = 29.5, PLIES_KBB = 31.6, PLIES_KBN = 68.8;

}  // namespace

static void test_conversion_floors() {
    const std::vector<Family> fams = {
        { "KQ-K",  { QUEEN },          FLOOR_KQ,  PLIES_KQ  },
        { "KR-K",  { ROOK },           FLOOR_KR,  PLIES_KR  },
        { "KBB-K", { BISHOP, BISHOP }, FLOOR_KBB, PLIES_KBB },
        { "KBN-K", { BISHOP, KNIGHT }, FLOOR_KBN, PLIES_KBN },
    };

    // Each playout is a cold search on one thread at a node budget, so they
    // are independent and run on all cores; the bounds are read afterwards in
    // order.
    struct Job { size_t family; std::string fen; int plies = -1; };
    std::vector<Job> jobs;
    std::vector<int> generated(fams.size(), 0);
    for (size_t k = 0; k < fams.size(); ++k) {
        Lcg rng(0x5E9D18ULL);           // same seed for every family
        for (int i = 0; i < CONVERSION_SAMPLE; ++i) {
            std::string fen;
            if (!random_family(rng, fen, WHITE, fams[k].pieces)) continue;
            ++generated[k];
            jobs.push_back({k, fen});
        }
    }
    // The longest playouts (the minor-piece mates) are started first.
    std::stable_sort(jobs.begin(), jobs.end(),
                     [](const Job& a, const Job& b) { return a.family > b.family; });
    std::atomic<size_t> next{0};
    auto work = [&] {
        for (size_t j; (j = next.fetch_add(1)) < jobs.size();)
            jobs[j].plies = mate_playout_plies(jobs[j].fen, WHITE, conv_nodes);
    };
    const size_t workers = std::clamp<size_t>(std::thread::hardware_concurrency(), 1, jobs.size());
    std::vector<std::thread> pool;
    for (size_t w = 1; w < workers; ++w)
        pool.emplace_back(work);
    work();
    for (std::thread& t : pool)
        t.join();

    if (conv_list)
        for (const Job& job : jobs)
            std::printf("playout %s %d %s\n", fams[job.family].name, job.plies, job.fen.c_str());

    for (size_t k = 0; k < fams.size(); ++k) {
        const Family& f = fams[k];
        char label[96];
        std::snprintf(label, sizeof(label), "%s conversion floor", f.name);
        begin_section(label);
        int converted = 0, plies = 0;
        for (const Job& job : jobs) {
            if (job.family == k && job.plies >= 0) {
                ++converted;
                plies += job.plies;
            }
        }
        const int sampled = generated[k];
        const double mean = converted ? double(plies) / converted : 0.0;
        std::printf("%d/%d (floor %d), mean %.1f plies (ceiling %.1f) ",
                    converted, sampled, f.floor_, mean, f.max_mean_plies);
        EXPECT(sampled == CONVERSION_SAMPLE);
        EXPECT(converted >= f.floor_);
        EXPECT(mean <= f.max_mean_plies);
        // Stale bounds: the family has improved past them.
        EXPECT(converted <= f.floor_ + STALE_FLOOR_HEADROOM);
        EXPECT(mean >= f.max_mean_plies * STALE_PLIES_RATIO);
        end_section();
    }
}

// How many drawn endings look won: positions from games that ended drawn, so
// the bound is on the count and not on any one position.
static void test_drawn_ending_bias(const std::string& path) {
    begin_section("drawn endings not scored as clear wins");
    std::ifstream in(path);
    EXPECT(static_cast<bool>(in));
    if (!in) {
        std::fprintf(stderr, "  FAIL: cannot open %s\n", path.c_str());
        end_section();
        return;
    }
    // A "clear win" claim on a drawn position. Deliberately generous: we are
    // catching gross misvaluation, not asking for a perfect zero.
    constexpr int CLEAR_WIN = 250;
    // A little above the count read, so that unrelated changes do not trip it.
    constexpr int MAX_CLAIMED_WINS = 26;

    int total = 0, claimed = 0;
    std::string line;
    while (std::getline(in, line)) {
        if (line.empty() || line[0] == '#') continue;
        const std::size_t c0 = line.find(" c0 ");
        const std::string fen = (c0 == std::string::npos) ? line : line.substr(0, c0);
        ++total;
        if (std::abs(eval_white(fen)) >= CLEAR_WIN) ++claimed;
    }
    std::printf("%d/%d >= %dcp (budget %d) ", claimed, total, CLEAR_WIN, MAX_CLAIMED_WINS);
    EXPECT(total >= 60);
    EXPECT(claimed <= MAX_CLAIMED_WINS);
    end_section();
}

// ---- Mate-drive gradients: the static knowledge each conversion rests on ----

static void test_kbnk_corner_preference() {
    // Same dark-squared bishop (d2) and knight (f3) in both positions; only the
    // bare king moves. Its bishop-coloured corners are a1 / h8, so the defender
    // near a1 must score better for White than the mirror near the wrong corner.
    begin_section("KBNK drives toward the bishop-coloured corner");
    int right = eval_white("8/8/8/8/4K3/5N2/3B4/k7 b - - 0 1");  // black king a1 (dark, right)
    int wrong = eval_white("k7/8/8/8/4K3/5N2/3B4/8 b - - 0 1");  // black king a8 (light, wrong)
    EXPECT(right > wrong);
    end_section();

    // Light-squared bishop (d3): the correct pair reverses to a8 / h1. King,
    // knight and edge distances are equal between these two positions, so this
    // isolates the other diagonal-potential orientation.
    begin_section("KBNK light bishop reverses the target-corner diagonal");
    right = eval_white("k7/8/8/8/4K3/3B1N2/8/8 b - - 0 1");  // black king a8 (light, right)
    wrong = eval_white("8/8/8/8/4K3/3B1N2/8/k7 b - - 0 1");  // black king a1 (dark, wrong)
    EXPECT(right > wrong);
    end_section();
}

// The bishop pair mates in any corner, so its drive rewards the edge, then the
// corner, then the attacking king close by.
static void test_kbbk_drive_gradient() {
    begin_section("KBBK drive: the edge beats the centre");
    const int centre = eval_white("8/8/8/3k1B2/5B2/4K3/8/8 b - - 0 1");   // bK d5
    const int edge   = eval_white("8/8/8/5B2/5B2/4K3/8/4k3 b - - 0 1");   // bK e1
    EXPECT(edge > centre);
    end_section();

    begin_section("KBBK drive: the corner beats the edge");
    const int corner = eval_white("8/8/8/5B2/5B2/2K5/8/k7 b - - 0 1");    // bK a1
    const int side   = eval_white("8/8/8/5B2/5B2/k1K5/8/8 b - - 0 1");    // bK a3
    EXPECT(corner > side);
    end_section();

    begin_section("KBBK drive: the attacking king approaches");
    const int near_king = eval_white("k7/8/2K5/5B2/5B2/8/8/8 b - - 0 1"); // wK c6
    const int far_king  = eval_white("k7/8/8/5B2/5B2/8/8/6K1 b - - 0 1"); // wK g1
    EXPECT(near_king > far_king);
    end_section();
}

// A won KBN-K (DTZ 52) where a badly weighted drive lets the king fork both
// minors by move 2. The winning side must still own both after a few moves.
static void test_kbnk_keeps_both_minors() {
    begin_section("KBNK0061: the drive never hands over a minor piece");
    Board b;
    b.set_fen("8/8/8/2K5/8/3k4/8/N1B5 w - - 0 1");
    // A persistent table, 60,000 nodes a move and no depth limit: other
    // budgets do not reproduce the fork.
    TranspositionTable tt(16);
    std::atomic_bool stop{false};
    auto searcher = std::make_unique<Searcher>(tt, stop);
    bool keeps_both = true;
    for (int ply = 0; ply < 10; ply++) {
        MoveList ml;
        b.gen_legal(ml);
        if (ml.empty())
            break;
        SearchLimits lim;
        lim.nodes = 60000;
        Move m = searcher->search(b, lim).bestmove;
        if (m == MOVE_NONE)
            break;
        b.make_move(m);
        if (popcount(b.piece_bb(WHITE, BISHOP)) != 1
            || popcount(b.piece_bb(WHITE, KNIGHT)) != 1) {
            keeps_both = false;
            break;
        }
    }
    EXPECT(keeps_both);
    end_section();
}

// KPK against the tablebase: a won position scores at least a known win for
// the pawn's side, a drawn one exactly 0. Read without the rule-50 damping.

static void test_kpk_matches_syzygy() {
    begin_section("KPK: every 17th position scores as the tablebase's verdict");
    EXPECT(Syzygy::init(kpk_fixture_path().string()));
    const auto ev = std::make_unique<Evaluator>();   // too large for the stack
    int index = 0, legal = 0, unprobed = 0, wrong_sign = 0, below_known_win = 0;
    for (int strong = 0; strong < 2; ++strong) {
        for (int pawn = 8; pawn < 56; ++pawn) {
            for (int sk = 0; sk < 64; ++sk) {
                for (int wk = 0; wk < 64; ++wk) {
                    if (sk == pawn || wk == pawn || sk == wk)
                        continue;
                    for (int stm = 0; stm < 2; ++stm) {
                        if (++index % 17)
                            continue;
                        char grid[64] = {};
                        grid[pawn] = strong == 0 ? 'P' : 'p';
                        grid[sk] = strong == 0 ? 'K' : 'k';
                        grid[wk] = strong == 0 ? 'k' : 'K';
                        std::string fen;
                        for (int r = 7; r >= 0; --r) {
                            int run = 0;
                            for (int f = 0; f < 8; ++f) {
                                const char c = grid[r * 8 + f];
                                if (!c) { ++run; continue; }
                                if (run) { fen += char('0' + run); run = 0; }
                                fen += c;
                            }
                            if (run) fen += char('0' + run);
                            if (r) fen += '/';
                        }
                        fen += stm == 0 ? " w - - 0 1" : " b - - 0 1";
                        Board b;
                        if (!b.try_set_fen(fen, /*validate_legal_position=*/true))
                            continue;
                        ++legal;
                        const auto wdl = Syzygy::probe_wdl(b, 7, true);
                        if (!wdl) {
                            ++unprobed;
                            continue;
                        }
                        const int score = ev->evaluate_undamped(b);   // side to move's view
                        const int verdict = int(*wdl);
                        const int sign = (score > 0) - (score < 0);
                        if (sign != (verdict > 0) - (verdict < 0)) {
                            if (++wrong_sign <= 5)
                                std::fprintf(stderr, "  KPK %s: WDL %d, evaluation %d\n",
                                             fen.c_str(), verdict, score);
                        } else if (verdict != 0 && std::abs(score) < KNOWN_WIN) {
                            ++below_known_win;
                        }
                    }
                }
            }
        }
    }
    Syzygy::clear();
    std::printf("%d legal, %d unprobed, %d of the wrong sign, %d decided below a known win ",
                legal, unprobed, wrong_sign, below_known_win);
    EXPECT(legal > 35000);
    EXPECT(unprobed == 0);
    EXPECT(wrong_sign == 0);
    EXPECT(below_known_win == 0);
    end_section();
}

// The pawnless scale: a side without pawns and at most a minor piece ahead, in
// middlegame values, cannot force mate. A queen against two minors is not such
// a case. Scales are in 256ths; Black is to move throughout.
struct PawnlessRow { const char* fen; int scale; const char* note; };
static const PawnlessRow PAWNLESS_ROWS[] = {
        { "4k3/8/8/2bn4/8/8/8/3QK3 b - - 0 1", 256, "KQ-KBN unscaled" },
        { "4k3/8/8/2bb4/8/8/8/3QK3 b - - 0 1", 256, "KQ-KBB unscaled" },
        { "4k3/8/8/2nn4/8/8/8/3QK3 b - - 0 1", 256, "KQ-KNN unscaled" },
        { "4k3/8/8/2r5/8/8/8/3QK3 b - - 0 1",  256, "KQ-KR unscaled" },
        { "4k3/8/8/2b5/8/8/8/3RK3 b - - 0 1",  15, "KR-KB near draw, the low step of 256" },
        { "4k3/8/8/2n5/8/8/8/3BK3 b - - 0 1",   0, "KB-KN dead draw" },
        { "4k3/8/8/2r5/8/8/8/2BRK3 b - - 0 1", 58, "KRB-KR near draw, the high step of 256" },
        { "4k3/8/8/2r5/8/8/8/2NRK3 b - - 0 1", 58, "KRN-KR near draw, the high step of 256" },
        { "4k3/8/8/2rb4/8/8/8/3QK3 b - - 0 1", 58, "KQ-KRB near draw, the high step of 256" },
};

static void test_pawnless_scale_truth_table() {
    for (const PawnlessRow& row : PAWNLESS_ROWS) {
        begin_section(row.note);
        Board b;
        b.set_fen(row.fen);
        EXPECT_EQ(pawnless_scale(b, WHITE), row.scale);
        end_section();
    }

    // Served from White's side at depth 1: the bound lies between a scaled and
    // an unscaled score.
    static const char* QUEEN_WINS[] = {
        "8/8/3nb3/4k3/8/8/8/K6Q b - - 1 1",
        "8/8/3nn3/4k3/8/8/8/K6Q b - - 1 1",
        "8/8/3bb3/4k3/8/8/8/K6Q b - - 1 1",
    };
    begin_section("KQ against two minors is served as the queen's win");
    for (const char* fen : QUEEN_WINS)
        EXPECT(-search_score(fen, 1) > 150);
    end_section();
}

// The wrong rook-pawn bishop. Quiescence must not prune the king's capture of
// an underpromoted piece, which holds the draw. Each position must read a draw
// at depths 8 to 14 within a node cap.
static const char* WRONG_BISHOP_FENS[] = {
    "7k/8/6KP/8/8/8/8/5B2 w - - 0 1",   // suite_v2 89
    "k7/8/PK6/8/8/8/8/2B5 w - - 0 1",   // the a-file
    "5b2/8/8/8/8/6kp/8/7K b - - 0 1",   // colours reversed
    "7k/7P/6K1/8/8/3B4/8/8 w - - 0 1",  // on its false PV, stalemate near
};
static constexpr int64_t WRONG_BISHOP_NODE_CAP = 200000;

// Every position the endgame suites and the recogniser tables use equals its
// colour mirror. The pawnless tie once scaled a position and its mirror
// differently; a recogniser that keys on White is the same defect class.
static void test_colour_mirror(const std::vector<EpdEntry>& entries,
                               const std::string& draws_path) {
    std::vector<std::string> fens;
    for (const EpdEntry& e : entries)
        fens.push_back(e.fen);
    std::ifstream in(draws_path);
    std::string line;
    int draws = 0;
    while (std::getline(in, line)) {
        if (line.empty() || line[0] == '#') continue;
        const std::size_t c0 = line.find(" c0 ");
        fens.push_back(c0 == std::string::npos ? line : line.substr(0, c0));
        ++draws;
    }
    for (const PawnlessRow& row : PAWNLESS_ROWS)
        fens.emplace_back(row.fen);
    for (const char* fen : WRONG_BISHOP_FENS)
        fens.emplace_back(fen);

    begin_section("colour mirror: endgame suites and recogniser positions");
    int asymmetric = 0;
    for (const std::string& fen : fens) {
        const int a = eval_white(fen);
        const int m = -eval_white(mirror_fen(fen));
        if (a != m && asymmetric++ < 5)
            std::printf("    asymmetric: %s (%d vs %d)\n", fen.c_str(), a, m);
    }
    std::printf("%zu positions (%d drawn games) ", fens.size(), draws);
    EXPECT(draws >= 60);
    EXPECT_EQ(asymmetric, 0);
    end_section();
}

static void test_wrong_bishop_draw_in_search() {
    const auto& FENS = WRONG_BISHOP_FENS;
    constexpr int64_t NODE_CAP = WRONG_BISHOP_NODE_CAP;
    begin_section("KBP-K wrong bishop reads a draw at depths 8-14");
    for (const char* fen : FENS) {
        for (int depth = 8; depth <= 14; ++depth) {
            Board b;
            b.set_fen(fen);
            TranspositionTable tt(8);
            std::atomic_bool stop{false};
            SearchLimits lim;
            lim.depth = depth;
            lim.nodes = NODE_CAP;
            auto searcher = std::make_unique<Searcher>(tt, stop);
            const SearchResult r = searcher->search(b, lim);
            EXPECT_EQ(r.depth, depth);
            EXPECT(std::abs(r.score) <= DRAW_TOL);
        }
    }
    end_section();
}

// A recognised draw takes no correction: the histories trained by the drawn
// side's own root would overwrite the 0. Read from fresh tables and after two
// lost positions with the same pawns.
static void test_recognised_draw_takes_no_correction() {
    constexpr int64_t NODE_CAP = WRONG_BISHOP_NODE_CAP;
    begin_section("a recognised draw reads a draw from its own root's training, depths 8-14");
    for (int depth = 8; depth <= 14; ++depth) {
        Board b;
        b.set_fen("5k2/8/6KP/8/8/8/8/5B2 b - - 0 1");
        TranspositionTable tt(8);
        std::atomic_bool stop{false};
        SearchLimits lim;
        lim.depth = depth;
        lim.nodes = NODE_CAP;
        auto searcher = std::make_unique<Searcher>(tt, stop);
        const SearchResult r = searcher->search(b, lim);
        EXPECT_EQ(r.depth, depth);
        EXPECT(std::abs(r.score) <= DRAW_TOL);
        if (std::abs(r.score) > DRAW_TOL)
            std::fprintf(stderr, "    depth %d reads %d\n", depth, r.score);
    }
    end_section();

    static const char* PRIMING[] = {
        "8/8/5K1P/8/8/8/k7/5B2 b - - 0 1",
        "8/8/6KP/8/8/8/8/k4B2 b - - 0 1",
    };
    begin_section("KBP-K wrong bishop reads a draw at depths 8-14 after trained tables");
    TranspositionTable tt(8);
    std::atomic_bool stop{false};
    auto searcher = std::make_unique<Searcher>(tt, stop);
    for (const char* fen : PRIMING) {
        Board b;
        b.set_fen(fen);
        SearchLimits lim;
        lim.depth = 12;
        searcher->search(b, lim);
    }
    for (const char* fen : WRONG_BISHOP_FENS) {
        for (int depth = 8; depth <= 14; ++depth) {
            Board b;
            b.set_fen(fen);
            SearchLimits lim;
            lim.depth = depth;
            lim.nodes = NODE_CAP;
            const SearchResult r = searcher->search(b, lim);
            EXPECT_EQ(r.depth, depth);
            EXPECT(std::abs(r.score) <= DRAW_TOL);
            if (std::abs(r.score) > DRAW_TOL)
                std::fprintf(stderr, "    %s depth %d reads %d\n", fen, depth, r.score);
        }
    }
    end_section();
}

// ---------------------------------------------------------------------------

int main(int argc, char** argv) {
    init_bitboards();
    init_attacks();
    Zobrist::init();
    init_eval_tables();

    std::string epd_path = "tests/endgames.epd";
    bool conversion = false;
    for (int i = 1; i < argc; ++i) {
        if (std::strcmp(argv[i], "--conversion") == 0) conversion = true;
        else if (std::strcmp(argv[i], "--nodes") == 0 && i + 1 < argc)
            conv_nodes = std::atoll(argv[++i]);
        else if (std::strcmp(argv[i], "--list") == 0) conv_list = true;
        else epd_path = argv[i];
    }

    if (conversion) {
        std::printf("Endgame conversion floors (%lld nodes per move, %u threads)\n",
                    static_cast<long long>(conv_nodes), std::thread::hardware_concurrency());
        test_conversion_floors();
        return harness_summary();
    }

    std::vector<EpdEntry> entries = load_epd(epd_path);
    if (entries.empty()) {
        std::fprintf(stderr, "FATAL: no EPD entries loaded from '%s'\n", epd_path.c_str());
        return 1;
    }
    // The drawn-endings corpus sits beside the verdict file.
    const size_t slash = epd_path.find_last_of("/\\");
    const std::string dir = slash == std::string::npos ? std::string() : epd_path.substr(0, slash + 1);

    std::printf("Endgame regression suite (%zu positions)\n", entries.size());
    test_epd_verdicts(entries);
    test_near_mate_recognition();
    test_drawn_ending_bias(dir + "endgame_draws.epd");
    test_kbnk_corner_preference();
    test_kbbk_drive_gradient();
    test_kbnk_keeps_both_minors();
    test_kpk_matches_syzygy();
    test_pawnless_scale_truth_table();
    test_wrong_bishop_draw_in_search();
    test_recognised_draw_takes_no_correction();
    test_colour_mirror(entries, dir + "endgame_draws.epd");

    return harness_summary();
}
