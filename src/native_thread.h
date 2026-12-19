#pragma once

// A thread with a stated stack size, for every thread that runs a search. The
// platforms' defaults differ from 512 KB to 8 MB, and a line to the ply cap
// needs far more in a debug or sanitizer build, so all get 8 MB.

#include <cstddef>
#include <functional>
#include <memory>

class NativeThread {
public:
    static constexpr std::size_t kStackBytes = std::size_t{8} * 1024 * 1024;

    NativeThread() noexcept = default;
    // Starts `body` on a new thread; throws std::system_error if the system
    // will not create one. An exception that leaves `body` ends the process
    // through std::terminate, as on a std::thread.
    explicit NativeThread(std::function<void()> body);
    ~NativeThread();

    NativeThread(NativeThread&& other) noexcept;
    NativeThread& operator=(NativeThread&& other) noexcept;
    NativeThread(const NativeThread&) = delete;
    NativeThread& operator=(const NativeThread&) = delete;

    [[nodiscard]] bool joinable() const noexcept { return handle_ != nullptr; }
    void join();

private:
    void* handle_ = nullptr;   // a HANDLE on Windows, a heap pthread_t elsewhere
};
