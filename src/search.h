#pragma once

// The search's public surface: one `go`'s value types (search_types.h), root
// helpers (search_root.h), diagnostics (search_diagnostics.h), move ordering
// (move_picker_core.h), the per-thread worker (search_worker.h) and the thread
// pool (search_thread_pool.h).

#include "search_types.h"
#include "search_root.h"
#include "search_worker.h"
#include "search_thread_pool.h"
