#pragma once

// Large pages for the big allocations: the transposition table, each thread's
// state and its history tables. One address-translation entry covers 2 MiB (or
// 1 GiB) instead of 4 KiB, so random probes miss far less.
// - Windows: VirtualAlloc(MEM_LARGE_PAGES) under the "Lock pages in memory"
//   right, enabled for the call.
// - Linux: reserved 1 GiB pages for allocations that large, then transparent
//   huge pages on a 2 MiB-aligned mapping.
// - macOS and others: none to ask for.
// Every request falls back silently to ordinary pages. Memory comes zeroed and
// is released with release().

#include <cstddef>
#include <memory>
#include <new>
#include <utility>

namespace large_pages {

// Whether new allocations ask for large pages: the LargePages UCI option. An
// allocation keeps what it got; the engine reallocates when the option moves.
void set_enabled(bool on) noexcept;
[[nodiscard]] bool enabled() noexcept;
// The option's default: true unless built with -DLARGE_PAGES=OFF.
[[nodiscard]] bool default_enabled() noexcept;

// `bytes` of zeroed memory, or nullptr when the system has none to give.
[[nodiscard]] void* allocate(std::size_t bytes) noexcept;
void release(void* p) noexcept;

// What the live allocations got: On, all that asked got large pages; Partial,
// some did; Off, the option is off; NotAvailable, the option is on and none
// could be given.
enum class Status { On, Partial, Off, NotAvailable };
[[nodiscard]] Status status() noexcept;
[[nodiscard]] const char* status_name(Status status) noexcept;

}  // namespace large_pages

// An owning pointer to one object on large_pages memory.
template<class T>
struct LargePageDeleter {
    void operator()(T* p) const noexcept {
        if (!p)
            return;
        p->~T();
        large_pages::release(p);
    }
};
template<class T>
using LargePagePtr = std::unique_ptr<T, LargePageDeleter<T>>;

// Constructs a T on large_pages memory; throws std::bad_alloc when there is
// none. The memory is page aligned, which covers every alignment T needs.
template<class T, class... Args>
[[nodiscard]] LargePagePtr<T> make_large_page(Args&&... args) {
    static_assert(alignof(T) <= 4096, "large_pages memory is page aligned");
    void* memory = large_pages::allocate(sizeof(T));
    if (!memory)
        throw std::bad_alloc();
    try {
        return LargePagePtr<T>(::new (memory) T(std::forward<Args>(args)...));
    } catch (...) {
        large_pages::release(memory);
        throw;
    }
}
