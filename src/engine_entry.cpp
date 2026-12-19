#include <atomic>
#include <csignal>
#include <iostream>
#include <string>
#include <thread>

#include "attacks.h"
#include "bitboard.h"
#include "constants.h"
#include "engine.h"
#include "engine_command.h"
#include "engine_entry.h"
#include "native_thread.h"
#include "eval.h"
#include "output_sink.h"
#include "uci_protocol.h"
#include "version.h"
#include "zobrist.h"

int run_engine(int argc, char* argv[]) {
    install_fatal_error_report();
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(nullptr);

#ifndef _WIN32
    // A GUI that closes our stdout must not kill the engine by a signal.
    // Without SIGPIPE the write fails instead, and the output sink ends the
    // engine at the first failed write, as on Windows.
    std::signal(SIGPIPE, SIG_IGN);
#endif

    init_bitboards();
    init_attacks();
    Zobrist::init();
    init_eval_tables(g_eval_params);
#ifdef BASILISK_TUNE
    load_eval_file_if_set();
#endif

    // A universal binary's tier names itself: which one runs is the CPU's choice.
#ifdef BASILISK_UNIVERSAL_TIER
    write_output_line(engine_version_info()
                   + " by " + std::string(engineAuthor) + " (" BASILISK_UNIVERSAL_TIER ")");
#else
    write_output_line(engine_version_info()
                   + " by " + std::string(engineAuthor));
#endif

    EngineCommandQueue command_queue;
    std::atomic_bool stop_requested{false};
    std::atomic_bool ponderhit_requested{false};
    std::atomic_bool searching{false};
    std::atomic_uint64_t control_epoch{0};

    Engine      engine(command_queue, stop_requested, ponderhit_requested, searching, control_epoch);
    UciProtocol uciProtocol(command_queue, stop_requested, ponderhit_requested, searching, control_epoch);

    // The engine thread runs the main searcher: a stated stack, as the
    // helpers have (native_thread.h).
    NativeThread engineThread([&engine] { engine.start(); });
    int status = 0;
    if (argc > 1) {
        std::string command_line = argv[1];
        for (int i = 2; i < argc; ++i)
            command_line += std::string(" ") + argv[i];
        status = uciProtocol.RunArguments(command_line);
    } else {
        uciProtocol.UciLoop();
    }
    engineThread.join();

    return status;
}
