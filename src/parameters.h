#pragma once

#include <cstdint>
#include <string>
#include <vector>

#include "board.h"
#include "search_params.h"

class Parameters {
public:
    Board board;

    int move_time;           // [ms]
    int white_time;          // [ms]
    int white_increment;     // [ms]
    int black_time;          // [ms]
    int black_increment;     // [ms]
    int depth;

    int     move_overhead;   // [ms]
    int     multipv;         // lines reported per depth (MultiPV option)
    int     hash_mb;        // TT size in MB
    int     threads;        // search worker count
    bool    large_pages;    // LargePages: the big allocations ask for large pages
    int64_t nodes;          // node limit (0 = unlimited)
    int     movestogo;      // moves until next time control (0 = sudden death)
    bool    clock = false;    // the `go` named wtime, btime, winc or binc, whatever its value
    bool    infinite = false; // the `go` said infinite: wait for stop even when done
    int     mate;           // mate search target in moves (0 = disabled)
    int     perft;          // perft depth requested via go perft (0 = disabled)
    bool    ponder;         // go ponder mode
    bool    ponder_enabled;  // UCI Ponder option advertised to the GUI
    std::vector<Move> search_moves; // root move restriction from go searchmoves
    std::string syzygy_path; // semicolon-separated Syzygy tablebase paths
    int     syzygy_probe_depth;
    int     syzygy_probe_limit;
    bool    syzygy_50_move_rule;
    bool    show_wdl;        // UCI_ShowWDL: win, draw and loss rates on every info line
    bool    tm_debug;        // hidden TM_Debug check: log per-move time accounting
    bool    diag;            // hidden Diag check: end-of-search diagnostic counters
#if defined(BASILISK_TUNE) || defined(BASILISK_DIAGNOSTIC)
    bool    decision_trace;  // bounded plies 1-2 search-decision trace
    int     pricing_every;   // probe every N-th pruning decision (0 = off)
#endif
#ifdef BASILISK_ABLATION
    int     eval_ablation_mask;  // matched evaluation-family removal mask, 0..127
#endif

    bool new_game    = false;  // set by "ucinewgame", cleared after engine processes it
    bool clear_hash  = false;  // set by "setoption name Clear Hash", cleared after engine clears TT
    bool syzygy_path_sent = false;  // set by "setoption name SyzygyPath", cleared once the engine loads it

    SearchParams search_params; // tunable constants (exposed as UCI options under BASILISK_TUNE)

    Parameters();

    void reset();

    void reset_temporary_parameters();

    void set_option(const std::string &args);

    bool set_position(const std::string &args);

    void set_search_parameters(const std::string &args);

    static std::string uci_options();
    static int max_threads();
    static int max_hash_mb();

private:
    void set_search_parameter(const std::string &parameter, const std::string &value);

    static std::vector<std::string> search_parameters();
};

