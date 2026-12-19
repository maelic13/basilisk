#pragma once

// The process's one stdout sink: everything writes through it, so lines from
// different threads never interleave. It knows nothing of UCI.

#include <cstdlib>
#include <exception>
#include <iostream>
#include <mutex>
#include <string>
#include <string_view>

inline std::mutex& output_mutex() {
    static std::mutex mutex;
    return mutex;
}

// A failed write means the reader is gone, so the engine ends here and does
// not search on unread. The caller holds the output mutex and other threads
// are running, hence _Exit.
inline void end_if_output_lost() {
    if (std::cout)
        return;
    std::cerr << "stdout is closed; exiting.\n";
    std::_Exit(0);
}

inline void write_output(std::string_view text) {
    std::scoped_lock lock(output_mutex());
    std::cout << text;
    std::cout.flush();
    end_if_output_lost();
}

inline void write_output_line(std::string_view line) {
    std::scoped_lock lock(output_mutex());
    std::cout << line << '\n';
    std::cout.flush();
    end_if_output_lost();
}

// Reports an uncaught exception on stdout, where GUIs look, and exits;
// std::terminate alone would abort in silence. The dying thread may hold the
// output mutex, so the report does not wait for it.
[[noreturn]] inline void report_terminate() {
    std::string what = "std::terminate without an exception";
    if (const std::exception_ptr error = std::current_exception()) {
        try {
            std::rethrow_exception(error);
        } catch (const std::exception& e) {
            what = std::string("unhandled exception: ") + e.what();
        } catch (...) {
            what = "unhandled non-standard exception";
        }
    }
    {
        std::unique_lock lock(output_mutex(), std::try_to_lock);
        std::cout << "info string CRITICAL ERROR: " << what << "; exiting." << std::endl;
    }
    std::cerr << "CRITICAL ERROR: " << what << '\n';
    // _Exit, not exit: other threads are still running.
    std::_Exit(1);
}

inline void install_fatal_error_report() {
    std::set_terminate(report_terminate);
}
