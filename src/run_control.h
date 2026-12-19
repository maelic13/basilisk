#pragma once

#include <atomic>
#include <chrono>
#include <functional>
#include <thread>

// How the engine stops a run of many searches (`bench`, `wac`): its stop flag,
// and a test that says whether a control command has arrived since the run's
// own. A default control never stops the run.
struct RunControl {
    const std::atomic_bool* stop = nullptr;
    std::function<bool()> cancelled;
};

// Watches a RunControl for the length of a run. Each search has a flag of its
// own, because the pool raises it at every search's end to release the
// helpers; the watch raises it when the engine's is raised.
// The run clears its flag before each search and then reads stopped(): the
// watch records the stop before raising the flag, so one that lands in between
// is still seen.
class RunWatch {
public:
    RunWatch(const RunControl& control, std::atomic_bool& search_stop)
        : control_(control), search_stop_(search_stop) {
        if (control_.stop || control_.cancelled)
            thread_ = std::thread([this] { watch(); });
    }
    ~RunWatch() {
        done_.store(true, std::memory_order_release);
        if (thread_.joinable())
            thread_.join();
    }
    RunWatch(const RunWatch&) = delete;
    RunWatch& operator=(const RunWatch&) = delete;

    [[nodiscard]] bool stopped() const { return stopped_.load(std::memory_order_seq_cst); }

private:
    void watch() {
        while (!done_.load(std::memory_order_acquire)) {
            const bool flag = control_.stop && control_.stop->load(std::memory_order_acquire);
            if (flag || (control_.cancelled && control_.cancelled())) {
                stopped_.store(true, std::memory_order_seq_cst);
                search_stop_.store(true, std::memory_order_seq_cst);
                return;
            }
            std::this_thread::sleep_for(std::chrono::milliseconds(2));
        }
    }

    const RunControl& control_;
    std::atomic_bool& search_stop_;
    std::atomic_bool stopped_{false};
    std::atomic_bool done_{false};
    std::thread thread_;
};
