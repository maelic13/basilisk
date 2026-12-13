/// UCI protocol command parsing tests.
///
/// These tests exercise UciProtocol without starting a full Engine thread.
/// They intentionally avoid "isready", because that command waits for an
/// engine-side acknowledgement.

#include "engine_command.h"
#include "parameters.h"
#include "physical_memory.h"
#include "attacks.h"
#include "bitboard.h"
#include "zobrist.h"
#include "uci_protocol.h"
#include "version.h"
#include "test_harness.h"

#include <atomic>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

struct ProtocolRun {
    std::vector<EngineCommand> commands;
    std::string output;
    bool stop_requested = false;
    bool ponderhit_requested = false;
    bool searching = false;
    uint64_t epoch = 0;
};

class StreamRedirect {
public:
    StreamRedirect(const std::string& input, std::ostringstream& output)
        : input_(input)
        , old_in_(std::cin.rdbuf(input_.rdbuf()))
        , old_out_(std::cout.rdbuf(output.rdbuf())) {}

    ~StreamRedirect() {
        std::cin.rdbuf(old_in_);
        std::cout.rdbuf(old_out_);
    }

private:
    std::istringstream input_;
    std::streambuf* old_in_;
    std::streambuf* old_out_;
};

static ProtocolRun run_protocol(const std::string& input, int expected_commands) {
    EngineCommandQueue queue;
    std::atomic_bool stop_requested{false};
    std::atomic_bool ponderhit_requested{false};
    std::atomic_bool searching{false};
    std::atomic_uint64_t control_epoch{0};
    std::ostringstream output;

    {
        StreamRedirect redirect(input, output);
        UciProtocol protocol(queue, stop_requested, ponderhit_requested,
                             searching, control_epoch);
        protocol.UciLoop();
    }

    ProtocolRun run;
    for (int i = 0; i < expected_commands; ++i)
        run.commands.push_back(queue.wait_pop());
    run.output = output.str();
    run.stop_requested = stop_requested.load(std::memory_order_acquire);
    run.ponderhit_requested = ponderhit_requested.load(std::memory_order_acquire);
    run.searching = searching.load(std::memory_order_acquire);
    run.epoch = control_epoch.load(std::memory_order_acquire);
    return run;
}

static void test_quit_keeps_prior_go_order() {
    ProtocolRun run = run_protocol(
        "position startpos\n"
        "go movetime 100\n"
        "quit\n",
        3);

    begin_section("uci protocol: position queued before go");
    EXPECT(run.commands[0].type == EngineCommandType::Position);
    EXPECT_STR(run.commands[0].args, "startpos");
    EXPECT_EQ(static_cast<int>(run.commands[0].epoch), 0);
    end_section();

    begin_section("uci protocol: go queued before quit");
    EXPECT(run.commands[1].type == EngineCommandType::Go);
    EXPECT_STR(run.commands[1].args, "movetime 100");
    EXPECT_EQ(static_cast<int>(run.commands[1].epoch), 1);
    EXPECT(run.commands[2].type == EngineCommandType::Quit);
    EXPECT_EQ(static_cast<int>(run.commands[2].epoch), 1);
    end_section();

    begin_section("uci protocol: quit stops active search without advancing epoch");
    EXPECT(run.stop_requested);
    EXPECT(run.searching);
    EXPECT_EQ(static_cast<int>(run.epoch), 1);
    end_section();
}

static void test_go_ponder_queued() {
    ProtocolRun run = run_protocol(
        "go ponder wtime 1000 btime 1000\n"
        "quit\n",
        2);

    begin_section("uci protocol: go ponder queued with limits");
    EXPECT(run.commands[0].type == EngineCommandType::Go);
    EXPECT_STR(run.commands[0].args, "ponder wtime 1000 btime 1000");
    EXPECT_EQ(static_cast<int>(run.commands[0].epoch), 1);
    EXPECT(run.searching);
    end_section();
}

static void test_quit_keeps_prior_bench_order() {
    ProtocolRun run = run_protocol(
        "bench 13\n"
        "quit\n",
        2);

    begin_section("uci protocol: bench queued before quit");
    EXPECT(run.commands[0].type == EngineCommandType::Bench);
    EXPECT_STR(run.commands[0].args, "13");
    EXPECT_EQ(static_cast<int>(run.commands[0].epoch), 1);
    EXPECT(run.commands[1].type == EngineCommandType::Quit);
    EXPECT_EQ(static_cast<int>(run.commands[1].epoch), 1);
    end_section();
}

static void test_eof_enqueues_quit() {
    ProtocolRun run = run_protocol("position startpos\n", 2);

    begin_section("uci protocol: EOF queues quit after prior command");
    EXPECT(run.commands[0].type == EngineCommandType::Position);
    EXPECT(run.commands[1].type == EngineCommandType::Quit);
    EXPECT_EQ(static_cast<int>(run.commands[1].epoch), 0);
    EXPECT(run.stop_requested);
    end_section();
}

static void test_ponderhit_signal() {
    ProtocolRun run = run_protocol(
        "ponderhit\n"
        "quit\n",
        2);

    begin_section("uci protocol: ponderhit sets signal");
    EXPECT(run.ponderhit_requested);
    EXPECT(run.commands[0].type == EngineCommandType::PonderHit);
    EXPECT(run.commands[1].type == EngineCommandType::Quit);
    end_section();
}

static void test_go_resets_ponderhit() {
    ProtocolRun run = run_protocol(
        "ponderhit\n"
        "go ponder depth 1\n"
        "quit\n",
        3);

    begin_section("uci protocol: go resets a previous ponderhit");
    EXPECT(!run.ponderhit_requested);
    EXPECT(run.commands[0].type == EngineCommandType::PonderHit);
    EXPECT(run.commands[1].type == EngineCommandType::Go);
    end_section();
}

static void test_ponderhit_after_go_ponder_survives() {
    ProtocolRun run = run_protocol(
        "go ponder depth 1\n"
        "ponderhit\n"
        "quit\n",
        3);

    begin_section("uci protocol: ponderhit after go ponder is kept");
    EXPECT(run.ponderhit_requested);
    EXPECT(run.commands[0].type == EngineCommandType::Go);
    EXPECT(run.commands[1].type == EngineCommandType::PonderHit);
    end_section();
}

static void test_uci_output() {
    ProtocolRun run = run_protocol(
        "uci\n"
        "quit\n",
        1);

    begin_section("uci protocol: uci command emits engine id");
    EXPECT(run.output.find("id name Basilisk") != std::string::npos);
    EXPECT(run.output.find("id author") != std::string::npos);
    end_section();

    begin_section("uci protocol: uci command emits options and uciok");
    EXPECT(run.output.find("option name Threads") != std::string::npos);
    EXPECT(run.output.find("option name Ponder type check default false") != std::string::npos);
    EXPECT(run.output.find("option name UCI_ShowWDL type check default false") != std::string::npos);
#if defined(BASILISK_TUNE) || defined(BASILISK_DIAGNOSTIC)
    EXPECT(run.output.find("option name Diag type check default false") != std::string::npos);
    EXPECT(run.output.find("option name TM_Debug type check default false") != std::string::npos);
    EXPECT(run.output.find("option name DecisionTrace type check default false") != std::string::npos);
#else
    EXPECT(run.output.find("option name Diag") == std::string::npos);
    EXPECT(run.output.find("option name TM_Debug") == std::string::npos);
    EXPECT(run.output.find("option name DecisionTrace") == std::string::npos);
#endif
#ifdef BASILISK_ABLATION
    EXPECT(run.output.find("option name EvalAblationMask type spin default 0 min 0 max 127") != std::string::npos);
#else
    EXPECT(run.output.find("option name EvalAblationMask") == std::string::npos);
#endif
    // A Tune build exposes the kernel's search coordinates.
#if defined(BASILISK_TUNE)
    EXPECT(run.output.find("option name CoreRfpPerPly") != std::string::npos);
#else
    EXPECT(run.output.find("option name CoreRfpPerPly") == std::string::npos);
#endif
    EXPECT(run.output.find("uciok") != std::string::npos);
    end_section();
}


// ---------------------------------------------------------------------------
// 15.0.d: malformed input and counter boundaries.
//
// Contract: malformed input produces a DIAGNOSTIC and leaves the engine in a
// LEGAL state -- never a crash, never a silently corrupted board. These drive
// Parameters directly: UciProtocol only enqueues the raw argument string, so
// the parsing that can actually be malformed lives one layer down.
// ---------------------------------------------------------------------------

template <class Fn>
static std::string capture(Fn&& fn) {
    std::ostringstream out;
    std::streambuf* old = std::cout.rdbuf(out.rdbuf());
    fn();
    std::cout.rdbuf(old);
    return out.str();
}

static bool contains(const std::string& hay, const std::string& needle) {
    return hay.find(needle) != std::string::npos;
}

static const char* START_FEN =
    "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";

static void test_engine_version() {
    begin_section("engine name: a release reads its version");
    EXPECT_STR(format_engine_version("Basilisk", "1.11.0", "20261025", "f783ebb6", false),
               "Basilisk 1.11.0");
    EXPECT_STR(format_engine_version("Basilisk", "1.11.0", "20261025", "f783ebb6", true),
               "Basilisk 1.11.0");
    end_section();

    begin_section("engine name: a development build reads Stockfish's form");
    EXPECT_STR(format_engine_version("Basilisk", "1.11.0-dev", "20261025", "f783ebb6", false),
               "Basilisk dev-20261025-f783ebb6");
    EXPECT_STR(format_engine_version("Basilisk", "1.11.0-dev", "20261025", "f783ebb6", true),
               "Basilisk dev-20261025-m-f783ebb6");
    EXPECT_STR(format_engine_version("Basilisk", "1.11.0-dev", "20261025", "f783ebb6", true,
                                     "20250101-0123abcd"),
               "Basilisk dev-20250101-0123abcd");
    end_section();

    begin_section("engine name: without git, the compile date and nogit");
    const std::string nogit = format_engine_version("Basilisk", "1.11.0-dev", "", "", false);
    EXPECT(nogit.size() == std::string("Basilisk dev-20261025-nogit").size());
    EXPECT(nogit.rfind("Basilisk dev-", 0) == 0);
    EXPECT(nogit.substr(nogit.size() - 6) == "-nogit");
    end_section();

    ProtocolRun run = run_protocol("uci\nquit\n", 1);
    begin_section("engine name: id name reports it");
    EXPECT(run.output.find("id name " + engine_version_info()) != std::string::npos);
    end_section();
}

static void test_malformed_position_moves() {
    // (a) Non-ASCII move token. Rarog panicked here slicing UTF-8 (RAR-M26).
    // Basilisk compares whole tokens against generated legal moves, so the
    // token matches nothing -- but the contract still demands the diagnostic
    // and an unchanged, legal board.
    {
        Parameters p;
        const std::string out = capture([&] {
            p.set_position("startpos moves e2e4 \xE2\x99\x9A" "e7e5");
        });
        begin_section("15.0.d: non-ASCII move token is rejected, not sliced");
        EXPECT(contains(out, "Illegal move:"));
        // A rejected move list leaves the PREVIOUS position standing, not a
        // half-applied one.
        EXPECT_STR(p.board.get_fen(), std::string(START_FEN));
        end_section();
    }

    // (b) Stray UTF-8 continuation bytes are just bytes to a whole-token
    // comparison, and must stay that way.
    {
        Parameters p;
        const std::string out = capture([&] {
            p.set_position("startpos moves \x80\x80\x80\x80");
        });
        begin_section("15.0.d: stray UTF-8 continuation bytes are rejected");
        EXPECT(contains(out, "Illegal move:"));
        EXPECT_STR(p.board.get_fen(), std::string(START_FEN));
        end_section();
    }

    // (c) A move list longer than HISTORY_RESERVE (2048). The undo history is
    // a growable vector (8.6.10a), so this must simply work: no clamp, no
    // truncation, no crash. 3,000 plies of knight shuffling returns to the
    // start position with the halfmove clock advanced.
    {
        std::string cmd = "startpos moves";
        for (int i = 0; i < 750; ++i)
            cmd += " g1f3 g8f6 f3g1 f6g8";
        Parameters p;
        const std::string out = capture([&] { p.set_position(cmd); });
        begin_section("15.0.d: move list far beyond the history reservation");
        EXPECT(!contains(out, "Illegal move:"));
        EXPECT(contains(p.board.get_fen(),
                        "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq -"));
        end_section();
    }

    // (d) Truncated and nonsense position headers.
    {
        Parameters p;
        const std::string a = capture([&] { p.set_position(""); });
        const std::string b = capture([&] { p.set_position("fen"); });
        const std::string c = capture([&] { p.set_position("banana"); });
        const std::string d = capture([&] { p.set_position("startpos junk"); });
        begin_section("15.0.d: malformed position headers each diagnose");
        EXPECT(contains(a, "Incorrect position format."));
        EXPECT(contains(b, "Missing FEN fields."));
        EXPECT(contains(c, "Incorrect position format."));
        EXPECT(contains(d, "Incorrect position format."));
        EXPECT_STR(p.board.get_fen(), std::string(START_FEN));
        end_section();
    }
}

static void test_upper_case_move_text() {
    // Some GUIs send move text in upper case (`E2E4`, `e7e8Q`). Only the case
    // is forgiven: the token must still name a legal move, and the promotion
    // letter must still choose its piece.
    {
        Parameters p;
        const std::string out = capture([&] { p.set_position("startpos moves E2E4 e7e5"); });
        begin_section("upper-case move text: E2E4 is played as e2e4");
        EXPECT(!contains(out, "Illegal move:"));
        EXPECT(contains(p.board.get_fen(),
                        "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq "));
        end_section();
    }
    {
        Parameters q, n;
        const std::string out_q = capture([&] {
            q.set_position("fen 8/4P3/8/8/8/8/k7/4K3 w - - 0 1 moves e7e8Q");
        });
        const std::string out_n = capture([&] {
            n.set_position("fen 8/4P3/8/8/8/8/k7/4K3 w - - 0 1 moves E7E8N");
        });
        begin_section("upper-case move text: the promotion letter keeps its piece");
        EXPECT(!contains(out_q, "Illegal move:"));
        EXPECT(!contains(out_n, "Illegal move:"));
        EXPECT(contains(q.board.get_fen(), "4Q3/8/8/8/8/8/k7/4K3 b"));
        EXPECT(contains(n.board.get_fen(), "4N3/8/8/8/8/8/k7/4K3 b"));
        end_section();
    }
    {
        Parameters p;
        const std::string out = capture([&] { p.set_position("startpos moves E2E5"); });
        begin_section("upper-case move text: an illegal move is still rejected");
        EXPECT(contains(out, "Illegal move:"));
        EXPECT_STR(p.board.get_fen(), std::string(START_FEN));
        end_section();
    }
    {
        Parameters p;
        const std::string out = capture([&] { p.set_search_parameters("searchmoves E2E4 D2D4"); });
        begin_section("upper-case move text: searchmoves accepts it too");
        EXPECT(!contains(out, "Invalid searchmoves move:"));
        EXPECT_EQ(p.search_moves.size(), size_t{2});
        end_section();
    }
}

static void test_fen_counter_boundaries() {
    Parameters p;
    const std::string over = capture([&] {
        p.set_position("fen 4k3/8/8/8/8/8/8/4K3 w - - 0 100001");
    });
    begin_section("15.0.d: fullmove above the 100000 bound is refused");
    EXPECT(contains(over, "Invalid fullmove number."));
    EXPECT_STR(p.board.get_fen(), std::string(START_FEN));
    end_section();

    const std::string at = capture([&] {
        p.set_position("fen 4k3/8/8/8/8/8/8/4K3 w - - 0 100000");
    });
    begin_section("15.0.d: fullmove at the bound is accepted");
    EXPECT(at.empty());
    EXPECT_STR(p.board.get_fen(), std::string("4k3/8/8/8/8/8/8/4K3 w - - 0 100000"));
    end_section();

    Parameters q;
    const std::string neg = capture([&] {
        q.set_position("fen 4k3/8/8/8/8/8/8/4K3 w - - -1 1");
    });
    begin_section("15.0.d: negative halfmove clock is refused");
    EXPECT(!neg.empty());
    EXPECT_STR(q.board.get_fen(), std::string(START_FEN));
    end_section();
}

static void test_malformed_go() {
    Parameters p;

    capture([&] { p.set_search_parameters("depth"); });
    begin_section("15.0.d: go with a missing value still leaves a usable depth");
    EXPECT(p.depth >= 1);
    end_section();

    capture([&] { p.set_search_parameters("depth banana"); });
    begin_section("15.0.d: go with a non-numeric value does not corrupt depth");
    EXPECT(p.depth >= 1);
    end_section();

    capture([&] { p.set_search_parameters("depth 99999999999999999999"); });
    begin_section("15.0.d: go depth overflowing int64 is ignored, not wrapped");
    EXPECT(p.depth >= 1);
    end_section();

    capture([&] { p.set_search_parameters("nodes -5 movetime -1000 movestogo -3"); });
    begin_section("15.0.d: negative go values clamp to zero, never negative");
    EXPECT(p.nodes >= 0);
    EXPECT(p.move_time >= 0);
    EXPECT(p.movestogo >= 0);
    end_section();

    capture([&] { p.set_search_parameters(""); });
    begin_section("15.0.d: bare go sets the default depth");
    EXPECT(p.depth >= 1);
    end_section();

    const std::string sm = capture([&] {
        p.set_search_parameters("searchmoves \xE2\x99\x9A");
    });
    begin_section("15.0.d: non-ASCII searchmoves token diagnoses, no move stored");
    EXPECT(contains(sm, "Invalid searchmoves move:"));
    EXPECT(p.search_moves.empty());
    end_section();
}

static void test_unknown_setoption() {
    Parameters p;
#ifdef BASILISK_ABLATION
    p.set_option("name EvalAblationMask value 511");
    begin_section("ablation mask clamps to its UCI range");
    EXPECT_EQ(p.eval_ablation_mask, 127);
    p.set_option("name EvalAblationMask value -1");
    EXPECT_EQ(p.eval_ablation_mask, 0);
    end_section();
#endif

    const std::string a = capture([&] { p.set_option("name NoSuchOption value 5"); });
    begin_section("15.0.d: unknown setoption name is diagnosed");
    EXPECT(contains(a, "NoSuchOption"));
    end_section();

    const std::string b = capture([&] { p.set_option("garbage"); });
    begin_section("15.0.d: setoption without a name is diagnosed");
    EXPECT(contains(b, "Incorrect setoption format."));
    end_section();

    const int before = p.hash_mb;
    const std::string c = capture([&] { p.set_option("name Hash"); });
    begin_section("15.0.d: known option missing its value is diagnosed, value kept");
    EXPECT(contains(c, "requires a value"));
    EXPECT_EQ(p.hash_mb, before);
    end_section();

    const std::string d = capture([&] { p.set_option("name Hash value banana"); });
    begin_section("15.0.d: known option with a non-numeric value is diagnosed");
    EXPECT(contains(d, "Invalid value for option"));
    EXPECT_EQ(p.hash_mb, before);
    end_section();
}

// Hash is bounded by the machine's total physical memory: the advertised
// maximum is that limit, and a value above it is refused at parse time with
// one notice, the setting unchanged.
static void test_hash_limit() {
    constexpr std::uint64_t MiB = std::uint64_t{1} << 20;
    begin_section("hash limit: physical memory in whole MiB, capped and floored");
    EXPECT_EQ(hash_limit_mb(0), kHashProtocolMaxMb);                       // not reported
    EXPECT_EQ(hash_limit_mb(16384 * MiB), 16384);
    EXPECT_EQ(hash_limit_mb(16384 * MiB + MiB - 1), 16384);                 // whole MiB only
    EXPECT_EQ(hash_limit_mb(MiB / 2), kHashMinMb);                          // held to the minimum
    EXPECT_EQ(hash_limit_mb((std::uint64_t{kHashProtocolMaxMb} - 1) * MiB), kHashProtocolMaxMb - 1);
    EXPECT_EQ(hash_limit_mb(std::uint64_t{kHashProtocolMaxMb} * MiB), kHashProtocolMaxMb);
    EXPECT_EQ(hash_limit_mb(std::uint64_t{1} << 62), kHashProtocolMaxMb);    // capped
    end_section();

    const int limit = Parameters::max_hash_mb();
    begin_section("hash limit: this machine reports its memory, read once");
    EXPECT(query_physical_memory_bytes() > 0);
    EXPECT_EQ(limit, hash_limit_mb(query_physical_memory_bytes()));
    EXPECT_EQ(limit, machine_hash_limit_mb());
    end_section();

    begin_section("hash limit: the uci option list advertises it");
    EXPECT(contains(Parameters::uci_options(),
                    "option name Hash type spin default 64 min 1 max " + std::to_string(limit) + "\n"));
    end_section();

    Parameters p;
    p.set_option("name Hash value 2");
    const std::string above = std::to_string(limit + 1);
    const std::string out = capture([&] { p.set_option("name Hash value " + above); });
    const std::string notice = "info string Hash value " + above + " is above the "
                             + std::to_string(limit)
                             + " MiB this machine can hold; the setting is unchanged.\n";
    begin_section("hash limit: a value above it is refused with one notice, the setting kept");
    EXPECT_STR(out, notice);
    EXPECT_EQ(p.hash_mb, 2);
    end_section();

    begin_section("hash limit: each setoption that sends it is announced; others are not");
    EXPECT_STR(capture([&] { p.set_option("name MultiPV value 2"); }), "");
    EXPECT_STR(capture([&] { p.set_option("name Hash value " + above); }), notice);
    EXPECT_EQ(p.hash_mb, 2);
    end_section();

    begin_section("hash limit: values within it behave as before");
    EXPECT_STR(capture([&] { p.set_option("name Hash value 0"); }), "");
    EXPECT_EQ(p.hash_mb, kHashMinMb);
    p.set_option("name Hash value " + std::to_string(limit));
    EXPECT_EQ(p.hash_mb, limit);
    end_section();
}

int main() {
    // 15.0.d drives Parameters, which builds real Boards and generates legal
    // moves; the protocol-only tests above never needed the attack tables.
    init_bitboards();
    init_attacks();
    Zobrist::init();
    std::printf("UCI protocol tests\n");
    std::printf("%s\n", std::string(62, '=').c_str());

    std::printf("\nGo / quit ordering\n");
    test_quit_keeps_prior_go_order();
    test_go_ponder_queued();

    std::printf("\nBench / quit ordering\n");
    test_quit_keeps_prior_bench_order();

    std::printf("\nEOF handling\n");
    test_eof_enqueues_quit();

    std::printf("\nPonderhit\n");
    test_ponderhit_signal();
    test_go_resets_ponderhit();
    test_ponderhit_after_go_ponder_survives();

    std::printf("\nUCI output\n");
    test_uci_output();
    test_engine_version();
    test_malformed_position_moves();
    test_upper_case_move_text();
    test_fen_counter_boundaries();
    test_malformed_go();
    test_unknown_setoption();
    test_hash_limit();

    return harness_summary();
}
