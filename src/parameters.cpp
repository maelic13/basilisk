#include <algorithm>
#include <cctype>
#include <cstdint>
#include <iostream>
#include <limits>
#include <regex>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

#include "board.h"
#include "constants.h"
#include "large_pages.h"
#include "eval.h"
#include "kernel_literals.h"
#include "parameters.h"
#include "physical_memory.h"
#include "output_sink.h"

namespace {

bool parse_bool_option(std::string value) {
    std::transform(value.begin(), value.end(), value.begin(),
                   [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
    return value == "true" || value == "1" || value == "yes" || value == "on";
}

// Case-insensitive match of an already-lowercased option name against
// the mixed-case spelling stringized from the SearchParams X-macro table.
// Cold path (setoption only) — per-call tolower is fine.
[[maybe_unused]] bool uci_option_name_is(const std::string& name_lower, const char* spelling) {
    size_t i = 0;
    for (; spelling[i] != '\0'; ++i) {
        if (i >= name_lower.size()
            || name_lower[i] != static_cast<char>(std::tolower(static_cast<unsigned char>(spelling[i]))))
            return false;
    }
    return i == name_lower.size();
}

bool parse_i64(const std::string& value, int64_t& out) {
    try {
        size_t pos = 0;
        long long parsed = std::stoll(value, &pos);
        if (pos != value.size())
            return false;
        out = static_cast<int64_t>(parsed);
        return true;
    } catch (...) {
        return false;
    }
}

bool parse_int(const std::string& value, int& out) {
    int64_t parsed = 0;
    if (!parse_i64(value, parsed)
        || parsed < std::numeric_limits<int>::min()
        || parsed > std::numeric_limits<int>::max()) {
        return false;
    }
    out = static_cast<int>(parsed);
    return true;
}

// GUIs differ in the case of their move text (`E2E4`, `e7e8Q`). A move is
// spelled in lower case, so folding the token forgives only its case: it
// must still match a legal move exactly.
std::string fold_move_text(std::string token) {
    std::transform(token.begin(), token.end(), token.begin(),
                   [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
    return token;
}

bool apply_uci_move(Board& board, const std::string& token) {
    const std::string text = fold_move_text(token);
    MoveList legal;
    board.gen_legal(legal);
    for (Move move : legal) {
        if (move_to_uci(move) == text) {
            board.make_move(move);
            return true;
        }
    }
    return false;
}

bool parse_legal_move(const Board& board, const std::string& token, Move& out) {
    const std::string text = fold_move_text(token);
    MoveList legal;
    board.gen_legal(legal);
    for (Move move : legal) {
        if (move_to_uci(move) == text) {
            out = move;
            return true;
        }
    }
    out = MOVE_NONE;
    return false;
}

bool is_go_parameter(const std::string& token) {
    return token == "searchmoves"
        || token == "ponder"
        || token == "wtime"
        || token == "btime"
        || token == "winc"
        || token == "binc"
        || token == "movestogo"
        || token == "depth"
        || token == "nodes"
        || token == "mate"
        || token == "perft"
        || token == "movetime"
        || token == "infinite";
}

} // namespace

#ifdef BASILISK_LITERAL_SCREEN
KernelLiterals g_kernel_literals;
#endif

Parameters::Parameters() {
    board.set_fen(std::string(startPosition));

    move_time       = 0;
    white_time      = 0;
    white_increment = 0;
    black_time      = 0;
    black_increment = 0;
    depth          = infiniteDepth;
    movestogo      = 0;
    clock          = false;
    infinite       = false;
    nodes          = 0;
    mate           = 0;
    perft          = 0;
    ponder         = false;
    search_moves.clear();

    move_overhead = defaultMoveOverhead;
    multipv      = 1;
    hash_mb      = 64;
    threads      = 1;
    large_pages  = large_pages::default_enabled();
    ponder_enabled = false;
    syzygy_path.clear();
    syzygy_probe_depth = 1;
    syzygy_probe_limit = 7;
    syzygy_50_move_rule = true;
    show_wdl          = false;
    tm_debug          = false;
    diag              = false;
#if defined(BASILISK_TUNE) || defined(BASILISK_DIAGNOSTIC)
    decision_trace    = false;
    pricing_every     = 0;
#endif
#ifdef BASILISK_ABLATION
    eval_ablation_mask = 0;
#endif
}

void Parameters::reset() {
    board.set_fen(std::string(startPosition));
    new_game = true;
    reset_temporary_parameters();
}

void Parameters::reset_temporary_parameters() {
    move_time       = 0;
    white_time      = 0;
    white_increment = 0;
    black_time      = 0;
    black_increment = 0;
    depth          = infiniteDepth;
    movestogo      = 0;
    clock          = false;
    infinite       = false;
    nodes          = 0;
    mate           = 0;
    perft          = 0;
    ponder         = false;
    search_moves.clear();
}

std::vector<std::string> Parameters::search_parameters() {
    return {"depth", "movetime", "wtime", "btime", "winc", "binc",
            "movestogo", "nodes", "mate", "perft"};
}

std::string Parameters::uci_options() {
    std::string opts =
           "option name Threads type spin default 1 min 1 max "
           + std::to_string(max_threads()) + "\n"
           "option name Hash type spin default 64 min " + std::to_string(kHashMinMb)
           + " max " + std::to_string(max_hash_mb()) + "\n"
           "option name Clear Hash type button\n"
           "option name LargePages type check default "
           + std::string(large_pages::default_enabled() ? "true" : "false") + "\n"
           "option name Ponder type check default false\n"
           "option name Move Overhead type spin default 10 min 0 max 5000\n"
           "option name MultiPV type spin default 1 min 1 max 256\n"
           "option name UCI_ShowWDL type check default false\n"
           "option name SyzygyPath type string default <empty>\n"
           "option name SyzygyProbeDepth type spin default 1 min 1 max 100\n"
           "option name Syzygy50MoveRule type check default true\n"
           "option name SyzygyProbeLimit type spin default 7 min 0 max 7\n";
#if defined(BASILISK_TUNE) || defined(BASILISK_DIAGNOSTIC)
    opts +=
        // TM diagnostic: advertised only in tune/dev builds so a
        // harness/GUI will actually send the setoption (fastchess/LB skip
        // unadvertised options); release builds keep a clean option list.
        "option name TM_Debug type check default false\n"
        // Diagnostic counters + lazy dual-eval audit.
        "option name Diag type check default false\n"
        // Bounded machine-readable decision trace (A.5.3).
        "option name DecisionTrace type check default false\n"
        // What pruning and reductions hide: probe every N-th decision.
        "option name Pricing type spin default 0 min 0 max 1000000\n";
#endif
#ifdef BASILISK_ABLATION
    opts += "option name EvalAblationMask type spin default 0 min 0 max 127\n";
#endif
#ifdef BASILISK_TUNE
    // Generated from the SearchParams X-macro table — the advertised
    // default IS the compiled default by construction: it is read from a
    // default-constructed struct, which carries the clusters' refits.
    const SearchParams compiled;
#define BASILISK_SEARCH_PARAM_OPT(field, uci, def, lo, hi)                    \
    opts += "option name " #uci " type spin default " + std::to_string(compiled.field) + \
            " min " + std::to_string(lo) + " max " + std::to_string(hi) + "\n";
    BASILISK_SEARCH_PARAMS(BASILISK_SEARCH_PARAM_OPT)
    BASILISK_KERNEL_SWITCHES(BASILISK_SEARCH_PARAM_OPT)
    BASILISK_B3_PARAMS(BASILISK_SEARCH_PARAM_OPT, BASILISK_SEARCH_PARAM_OPT,
                       BASILISK_SEARCH_PARAM_OPT)
    BASILISK_B4_PARAMS(BASILISK_SEARCH_PARAM_OPT, BASILISK_SEARCH_PARAM_OPT,
                       BASILISK_SEARCH_PARAM_OPT)
    BASILISK_B5_PARAMS(BASILISK_SEARCH_PARAM_OPT, BASILISK_SEARCH_PARAM_OPT,
                       BASILISK_SEARCH_PARAM_OPT)
#undef BASILISK_SEARCH_PARAM_OPT
#ifdef BASILISK_LITERAL_SCREEN
    // The kernel's literals (src/kernel_literals.h), for B.6.7's screen.
#define BASILISK_KERNEL_LITERAL_OPT(field, uci, value)                               \
    opts += "option name " #uci " type spin default " + std::to_string(value) +     \
            " min " + std::to_string(kernel_literal_min(value)) +                     \
            " max " + std::to_string(kernel_literal_max(value)) + "\n";
    BASILISK_KERNEL_LITERALS(BASILISK_KERNEL_LITERAL_OPT)
#undef BASILISK_KERNEL_LITERAL_OPT
#endif
    // The evaluation's structure coordinates and knobs (src/eval_structure.h).
    opts += eval_tune_option_lines();
#endif
    return opts;
}

// The advertised maximum must be exactly what the pool will actually accept,
// so both read the single definition in search_thread_pool.cpp. Advertising a
// maximum the pool then silently clamps is a protocol lie; advertising one it
// would honour is a 2 GB allocation waiting for a curious operator.
int Parameters::max_threads() {
    return max_search_threads();
}

// The same rule for Hash: the advertised maximum is the limit the option
// enforces, this machine's total physical memory (physical_memory.h).
int Parameters::max_hash_mb() {
    return machine_hash_limit_mb();
}

// A `go` with no limit searches until `stop`, or answers at the depth cap, as
// Stockfish's does; `go infinite` waits for `stop` even there. A `go` that
// names a clock is a clock search whatever the clock says: an empty, negative
// or unreadable one moves at once rather than searching without a limit.
void Parameters::set_search_parameters(const std::string& args) {
    reset_temporary_parameters();

    if (args.empty())
        return;

    std::vector<std::string> tokens;
    std::istringstream iss(args);
    std::string token;
    while (iss >> token)
        tokens.push_back(token);

    for (size_t i = 0; i < tokens.size(); ++i) {
        const std::string& parameter = tokens[i];

        if (parameter == "ponder") {
            ponder = true;
            continue;
        }
        if (parameter == "infinite") {
            infinite = true;
            depth = infiniteDepth;
            continue;
        }
        if (parameter == "searchmoves") {
            while (i + 1 < tokens.size() && !is_go_parameter(tokens[i + 1])) {
                const std::string& move_token = tokens[++i];
                Move move = MOVE_NONE;
                if (parse_legal_move(board, move_token, move)) {
                    search_moves.push_back(move);
                } else {
                    write_output_line("info string Invalid searchmoves move: " + move_token);
                    break;
                }
            }
            continue;
        }

        const auto params = Parameters::search_parameters();
        if (std::find(params.begin(), params.end(), parameter) == params.end())
            continue;
        if (parameter == "wtime" || parameter == "btime" || parameter == "winc" || parameter == "binc")
            clock = true;
        if (i + 1 >= tokens.size() || is_go_parameter(tokens[i + 1])) {
            write_output_line("info string Invalid " + parameter + " value.");
            continue;
        }

        set_search_parameter(parameter, tokens[++i]);
    }
}

void Parameters::set_search_parameter(const std::string& parameter, const std::string& value) {
    if (parameter == "nodes") {
        int64_t parsed = 0;
        if (parse_i64(value, parsed))
            nodes = std::max<int64_t>(0, parsed);
        return;
    }

    int parsed = 0;
    if (!parse_int(value, parsed))
        return;

    if (parameter == "depth")     { depth          = std::clamp(parsed, 1, infiniteDepth); return; }
    if (parameter == "movetime")  { move_time       = std::max(0, parsed); return; }
    if (parameter == "wtime")     { white_time      = std::max(0, parsed); return; }
    if (parameter == "winc")      { white_increment = std::max(0, parsed); return; }
    if (parameter == "btime")     { black_time      = std::max(0, parsed); return; }
    if (parameter == "binc")      { black_increment = std::max(0, parsed); return; }
    if (parameter == "movestogo") { movestogo      = std::max(0, parsed); return; }
    // `go mate N` searches until a mate in N or less is proven (the iterative
    // deepening's mate stop), not to a depth: a mate in N can need far more
    // than 2N - 1 plies of nominal depth to be seen.
    if (parameter == "mate") {
        mate = std::max(0, parsed);
        return;
    }
    if (parameter == "perft") {
        perft = std::max(0, parsed);
        return;
    }
}

void Parameters::set_option(const std::string& args) {
    std::smatch matches;

    // Extract option name (everything between "name " and either " value" or end-of-string)
    std::string name;
    // Constructed once: std::regex compiles its pattern in the constructor.
    // Cold for a GUI, but an SPSA run sends thousands of setoptions.
    // Function-local statics are thread-safe to
    // initialise, and setoption is single-threaded regardless.
    static const std::regex name_value_re(R"(name (.*?) value)");
    static const std::regex name_only_re(R"(name (.*))");
    static const std::regex value_re(R"(value (.*))");

    // The two branches deliberately share one extraction body — a regex
    // fallback chain, not a clone bug.
    if (std::regex_search(args, matches, name_value_re))
        name = matches[1].str();  // NOLINT(bugprone-branch-clone)
    else if (std::regex_search(args, matches, name_only_re))
        name = matches[1].str();
    else {
        write_output_line("info string Incorrect setoption format.");
        return;
    }

    // Trim trailing whitespace from name
    while (!name.empty() && name.back() == ' ') name.pop_back();

    std::string name_lower = name;
    std::transform(name_lower.begin(), name_lower.end(), name_lower.begin(),
                   [](unsigned char c) { return static_cast<char>(std::tolower(c)); });

    // Button-type options (no value)
    if (name_lower == "clear hash") {
        clear_hash = true;
        return;
    }

    // Extract value
    if (!std::regex_search(args, matches, value_re)) {
        write_output_line("info string Option '" + name + "' requires a value.");
        return;
    }
    const std::string value = matches[1].str();

    int parsed = 0;
    if (name_lower == "syzygypath") {
        syzygy_path = (value == "<empty>") ? std::string{} : value;
        syzygy_path_sent = true;
    } else if (name_lower == "ponder") {
        ponder_enabled = parse_bool_option(value);
    } else if (name_lower == "largepages") {
        large_pages = parse_bool_option(value);
    } else if (name_lower == "syzygy50moverule") {
        syzygy_50_move_rule = parse_bool_option(value);
    } else if (name_lower == "uci_showwdl") {
        show_wdl = parse_bool_option(value);
    } else if (name_lower == "diag") {
        // Diagnostic counters: advertised in TUNE builds, always
        // parseable. Enables the end-of-search `info string diag` dump and
        // the lazy dual-eval audit (served scores unchanged either way).
        diag = parse_bool_option(value);
#if defined(BASILISK_TUNE) || defined(BASILISK_DIAGNOSTIC)
    } else if (name_lower == "decisiontrace") {
        decision_trace = parse_bool_option(value);
#endif
    } else if (name_lower == "tm_debug") {
        // Diagnostic: advertised only in tune/dev builds (see
        // uci_options) but always parseable. When on, the search emits one
        // `info string tm ...` per move with the time budget, actual elapsed,
        // and the go-receipt->search-start dispatch delta.
        tm_debug = parse_bool_option(value);
    } else if (!parse_int(value, parsed)) {
        write_output_line("info string Invalid value for option '" + name + "': " + value);
    } else if (name_lower == "move overhead") {
        move_overhead = std::clamp(parsed, 0, 5000);
    } else if (name_lower == "multipv") {
        multipv = std::clamp(parsed, 1, 256);
    } else if (name_lower == "hash") {
        // Refused here, before anything is allocated: a table larger than the
        // machine must not depend on the allocator saying no, since macOS (and
        // Linux with overcommit) grants it lazily and the engine then stalls
        // filling it.
        const int limit = max_hash_mb();
        if (parsed > limit)
            write_output_line("info string Hash value " + std::to_string(parsed) + " is above the "
                           + std::to_string(limit)
                           + " MiB this machine can hold; the setting is unchanged.");
        else
            hash_mb = std::max(parsed, kHashMinMb);
    } else if (name_lower == "threads") {
        threads = std::clamp(parsed, 1, max_threads());
    } else if (name_lower == "syzygyprobedepth") {
        syzygy_probe_depth = std::clamp(parsed, 1, 100);
    } else if (name_lower == "syzygyprobelimit") {
        syzygy_probe_limit = std::clamp(parsed, 0, 7);
#if defined(BASILISK_TUNE) || defined(BASILISK_DIAGNOSTIC)
    } else if (name_lower == "pricing") {
        pricing_every = std::clamp(parsed, 0, 1'000'000);
#endif
#ifdef BASILISK_ABLATION
    } else if (name_lower == "evalablationmask") {
        eval_ablation_mask = std::clamp(parsed, 0, 127);
#endif
    }
#ifdef BASILISK_TUNE
    // Generated from the SearchParams X-macro table — same single
    // source as the struct defaults and the uci_options() advertisement.
#define BASILISK_SEARCH_PARAM_SET(field, uci, def, lo, hi) \
    else if (uci_option_name_is(name_lower, #uci)) { search_params.field = std::clamp(parsed, lo, hi); }
    BASILISK_SEARCH_PARAMS(BASILISK_SEARCH_PARAM_SET)
    BASILISK_KERNEL_SWITCHES(BASILISK_SEARCH_PARAM_SET)
    BASILISK_B3_PARAMS(BASILISK_SEARCH_PARAM_SET, BASILISK_SEARCH_PARAM_SET,
                       BASILISK_SEARCH_PARAM_SET)
    BASILISK_B4_PARAMS(BASILISK_SEARCH_PARAM_SET, BASILISK_SEARCH_PARAM_SET,
                       BASILISK_SEARCH_PARAM_SET)
    BASILISK_B5_PARAMS(BASILISK_SEARCH_PARAM_SET, BASILISK_SEARCH_PARAM_SET,
                       BASILISK_SEARCH_PARAM_SET)
#undef BASILISK_SEARCH_PARAM_SET
#ifdef BASILISK_LITERAL_SCREEN
#define BASILISK_KERNEL_LITERAL_SET(field, uci, value)                               \
    else if (uci_option_name_is(name_lower, #uci)) {                                 \
        g_kernel_literals.field = std::clamp(parsed, kernel_literal_min(value), kernel_literal_max(value)); \
    }
    BASILISK_KERNEL_LITERALS(BASILISK_KERNEL_LITERAL_SET)
#undef BASILISK_KERNEL_LITERAL_SET
#endif
    else if (set_eval_tune_option(name_lower, parsed)) {}
#endif
    // An unrecognised option name must not fall off the end of this chain in
    // silence, or a misspelled knob or an SPSA vector aimed at a non-TUNE
    // build would look like it had been applied. Diagnose it. `info
    // string` is the display-only channel, so a GUI offering options we do
    // not implement is unaffected beyond one log line.
    else {
        write_output_line("info string Unknown option: '" + name + "'");
    }
}

// Reject-and-retain: a rejected command reports why and leaves the previous
// board untouched (never half-applied). Returns false on rejection; what the
// process does about it is the Engine's policy.
bool Parameters::set_position(const std::string& args) {
    Board new_board;
    std::istringstream iss(args);
    std::string token;

    if (!(iss >> token)) {
        write_output_line("info string Incorrect position format.");
        return false;
    }

    bool moves_section = false;
    if (token == "startpos") {
        if (iss >> token) {
            if (token != "moves") {
                write_output_line("info string Incorrect position format.");
                return false;
            }
            moves_section = true;
        }
    } else if (token == "fen") {
        std::string fen;
        while (iss >> token) {
            if (token == "moves") {
                moves_section = true;
                break;
            }
            if (!fen.empty()) fen += ' ';
            fen += token;
        }

        if (fen.empty()) {
            write_output_line("info string Invalid FEN. Missing FEN fields.");
            return false;
        }

        if (auto r = new_board.try_set_fen(fen, /*validate_legal_position=*/true); !r) {
            write_output_line("info string " + r.error());
            return false;
        }
    } else {
        write_output_line("info string Incorrect position format.");
        return false;
    }

    if (moves_section) {
        while (iss >> token) {
            if (!apply_uci_move(new_board, token)) {
                write_output_line("info string Illegal move: " + token);
                return false;
            }
        }
    }

    board = std::move(new_board);
    return true;
}
