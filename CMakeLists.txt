cmake_minimum_required(VERSION 3.24)

set(COMP "auto" CACHE STRING "Compiler selection: auto, clang, gcc or llvm")
set_property(CACHE COMP PROPERTY STRINGS auto clang gcc llvm)

string(TOLOWER "${COMP}" _basilisk_compiler)
string(REPLACE "_" "-" _basilisk_compiler "${_basilisk_compiler}")

function(_basilisk_detect_darwin_processor out_var system_name processor)
    set(_processor "${processor}")
    if("${system_name}" STREQUAL "Darwin" AND _processor STREQUAL "")
        execute_process(
            COMMAND uname -m
            RESULT_VARIABLE _uname_result
            OUTPUT_VARIABLE _uname_processor
            ERROR_QUIET
            OUTPUT_STRIP_TRAILING_WHITESPACE
        )
        if(_uname_result STREQUAL "0")
            set(_processor "${_uname_processor}")
        endif()
    endif()
    string(TOLOWER "${_processor}" _processor)
    set("${out_var}" "${_processor}" PARENT_SCOPE)
endfunction()

if(_basilisk_compiler STREQUAL "auto")
    set(_basilisk_compiler "clang")
endif()

if(_basilisk_compiler STREQUAL "llvm")
    _basilisk_detect_darwin_processor(_basilisk_host_processor "${CMAKE_HOST_SYSTEM_NAME}" "${CMAKE_HOST_SYSTEM_PROCESSOR}")
    if(NOT CMAKE_HOST_SYSTEM_NAME STREQUAL "Darwin" OR NOT _basilisk_host_processor MATCHES "^(arm64|aarch64)$")
        message(FATAL_ERROR
            "COMP=llvm is only supported on Apple Silicon macOS. "
            "Detected host: ${CMAKE_HOST_SYSTEM_NAME}/${_basilisk_host_processor}"
        )
    endif()
    set(_basilisk_llvm_prefix "/opt/homebrew/opt/llvm")
    if(NOT EXISTS "${_basilisk_llvm_prefix}/bin/clang++")
        message(FATAL_ERROR "Homebrew LLVM was not found. Install it with: brew install llvm")
    endif()
    set(CMAKE_C_COMPILER "${_basilisk_llvm_prefix}/bin/clang" CACHE FILEPATH "C compiler" FORCE)
    set(CMAKE_CXX_COMPILER "${_basilisk_llvm_prefix}/bin/clang++" CACHE FILEPATH "C++ compiler" FORCE)
    set(CMAKE_AR "${_basilisk_llvm_prefix}/bin/llvm-ar" CACHE FILEPATH "Archive tool" FORCE)
    set(CMAKE_RANLIB "${_basilisk_llvm_prefix}/bin/llvm-ranlib" CACHE FILEPATH "Archive index tool" FORCE)
elseif(_basilisk_compiler STREQUAL "clang")
    set(CMAKE_C_COMPILER "clang" CACHE FILEPATH "C compiler" FORCE)
    set(CMAKE_CXX_COMPILER "clang++" CACHE FILEPATH "C++ compiler" FORCE)
elseif(_basilisk_compiler STREQUAL "gcc")
    set(CMAKE_C_COMPILER "gcc" CACHE FILEPATH "C compiler" FORCE)
    set(CMAKE_CXX_COMPILER "g++" CACHE FILEPATH "C++ compiler" FORCE)
else()
    # MSVC is not supported: BAS-P22 read it 14% slower than Clang.
    message(FATAL_ERROR "Unsupported COMP='${COMP}'. Use auto, clang, gcc or llvm.")
endif()

set(COMP "${_basilisk_compiler}" CACHE STRING "Compiler selection: auto, clang, gcc or llvm" FORCE)

project(basilisk VERSION 1.12.0 LANGUAGES CXX)

if(MSVC)
    message(FATAL_ERROR "MSVC is not supported; build with Clang or GCC")
endif()

_basilisk_detect_darwin_processor(_basilisk_system_processor "${CMAKE_SYSTEM_NAME}" "${CMAKE_SYSTEM_PROCESSOR}")
if(APPLE AND NOT _basilisk_system_processor MATCHES "^(arm64|aarch64)$")
    message(FATAL_ERROR
        "Basilisk macOS builds support Apple Silicon only; Intel macOS is not supported. "
        "Detected target: ${CMAKE_SYSTEM_NAME}/${_basilisk_system_processor}"
    )
endif()

message(STATUS "Basilisk compiler selection: ${COMP}")

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

function(_basilisk_detect_dist_os out_var)
    if(WIN32)
        set(_os "windows")
    elseif(APPLE)
        set(_os "macos")
    else()
        set(_os "linux")
    endif()
    set("${out_var}" "${_os}" PARENT_SCOPE)
endfunction()

function(_basilisk_detect_dist_arch out_var)
    string(TOLOWER "${CMAKE_SYSTEM_PROCESSOR}" _processor)
    if(_processor MATCHES "^(x86_64|amd64)$")
        set(_arch "x64")
    elseif(_processor MATCHES "^(aarch64|arm64)$")
        set(_arch "arm64")
    else()
        set(_arch "${_processor}")
    endif()
    set("${out_var}" "${_arch}" PARENT_SCOPE)
endfunction()

# A build's name in build/dist: basilisk-<version>-<os>-<arch>[-<tier>][-<kind>].
# The version is added at build time (cmake/dist-copy.cmake). An x64 build of
# one tier names it (base, sse41-popcnt, avx2, pext, or native); the universal
# binary holds all of them and arm64 has one, so neither names a tier. The
# release flavor built with PGO names no kind; anything else says what it is,
# so no binary takes another's name.
function(_basilisk_dist_stem out_var)
    _basilisk_detect_dist_os(_dist_os)
    _basilisk_detect_dist_arch(_dist_arch)
    set("${out_var}" "${_dist_os}-${_dist_arch}" PARENT_SCOPE)
endfunction()

function(_basilisk_dist_suffix out_var pgo)
    _basilisk_detect_dist_arch(_dist_arch)
    set(_suffix "")
    if(_dist_arch STREQUAL "x64" AND NOT BASILISK_UNIVERSAL)
        if(NOT PORTABLE_BUILD)
            set(_suffix "-native")
        elseif(USE_PEXT)
            set(_suffix "-pext")
        elseif(USE_AVX2)
            set(_suffix "-avx2")
        elseif(USE_SSE41_POPCNT)
            set(_suffix "-sse41-popcnt")
        else()
            set(_suffix "-base")
        endif()
    endif()
    if(TUNE)
        string(APPEND _suffix "-tune")
    elseif(DIAGNOSTIC)
        string(APPEND _suffix "-diag")
    elseif(ABLATION)
        string(APPEND _suffix "-ablate")
    endif()
    if(EVAL_RELATIONAL)
        string(APPEND _suffix "-relational")
    endif()
    if(PROFILE_SYMBOLS)
        string(APPEND _suffix "-profile")
    endif()
    string(TOLOWER "${CMAKE_BUILD_TYPE}" _build_type)
    if(_build_type AND NOT _build_type STREQUAL "release")
        string(APPEND _suffix "-${_build_type}")
    elseif(NOT pgo)
        string(APPEND _suffix "-nopgo")
    endif()
    if(SANITIZE AND NOT _build_type STREQUAL "debug")
        string(APPEND _suffix "-sanitize")
    endif()
    set("${out_var}" "${_suffix}" PARENT_SCOPE)
endfunction()

# ---------------------------------------------------------------------------
# Internal libraries
# ---------------------------------------------------------------------------

# Fathom Syzygy tablebase probing library (MIT). tbprobe.c includes tbchess.c.
set_source_files_properties(external/fathom/src/tbprobe.c PROPERTIES LANGUAGE CXX)
add_library(fathom STATIC
    external/fathom/src/tbprobe.c
)
target_include_directories(fathom PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}/external/fathom/src
)
target_compile_definitions(fathom PRIVATE TB_NO_HELPER_API)
target_compile_options(fathom PRIVATE -w)

# Core board library — shared by the engine, tests, and benchmarks
set(BOARD_SOURCES
    src/board.cpp
    src/bitboard.cpp
    src/move.cpp
    src/attacks.cpp
    src/zobrist.cpp
    src/threats.cpp
    src/large_pages.cpp
)
# LargePages' default (src/large_pages.h): ON asks for large pages unless the
# UCI option turns them off. OFF builds the other arm of a pooled NPS read with
# the same source.
option(LARGE_PAGES "Default of the LargePages UCI option" ON)
if(LARGE_PAGES)
    set(_basilisk_large_pages_default 1)
else()
    set(_basilisk_large_pages_default 0)
endif()
# The search-replay trace (src/board_trace.cpp): a measurement build that
# records every board operation the search makes, in order and with its
# result, to the file BASILISK_BOARD_TRACE_FILE names; tests/board_replay.cpp
# replays it. Configure a tree of its own with it ON, never a release: OFF
# leaves no code behind. board_replay always times the untraced board, so a
# trace tree builds that board a second time for it.
option(BASILISK_BOARD_TRACE "Record the search's board operations (a measurement build)" OFF)
set(_board_replay_board basilisk_board)
if(BASILISK_BOARD_TRACE)
    add_library(basilisk_board_untraced STATIC ${BOARD_SOURCES})
    target_include_directories(basilisk_board_untraced PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/src)
    target_compile_definitions(basilisk_board_untraced PRIVATE
        BASILISK_LARGE_PAGES_DEFAULT=${_basilisk_large_pages_default})
    set(_board_replay_board basilisk_board_untraced)
    list(APPEND BOARD_SOURCES src/board_trace.cpp)
endif()
add_library(basilisk_board STATIC ${BOARD_SOURCES})
target_compile_definitions(basilisk_board PRIVATE
    BASILISK_LARGE_PAGES_DEFAULT=${_basilisk_large_pages_default})
if(BASILISK_BOARD_TRACE)
    target_compile_definitions(basilisk_board PUBLIC BASILISK_BOARD_TRACE)
endif()
target_include_directories(basilisk_board PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}/src
)

# The node kernel: quiescence, negamax, the move picker and the history and
# correction tables with their policy. The driver in search_worker.cpp reaches
# it only through Searcher's kernel entry points, so a cluster built behind an
# umbrella option supplies its own list here while the driver stays shared.
# Cluster umbrellas (PROCESS, Cluster delivery shape): a Boolean option that
# compiles one search cluster in; it defaults OFF until the cluster's gate
# passes, then ON, and the old path stays compilable until its cleanup leaf.
# The kernel is Cluster 1, the selectivity core, which replaced the original
# kernel after B.2.4; that kernel was deleted on 2026-10-27.
set(BASILISK_SEARCH_KERNEL_SOURCES
    src/search_kernel_core.cpp
    src/search_history_core.cpp
    src/move_picker_core.cpp
    src/history_core.cpp
)

# Engine library — evaluation and search (depends on board)
set(BASILISK_ENGINE_SOURCES
    src/eval.cpp
    src/search_thread_pool.cpp
    src/search_worker.cpp
    src/search_root.cpp
    src/win_rate.cpp
    src/search_diagnostics.cpp
    src/search_pricing.cpp
    src/syzygy.cpp
    src/physical_memory.cpp
    src/native_thread.cpp
    ${BASILISK_SEARCH_KERNEL_SOURCES}
)
add_library(basilisk_engine STATIC ${BASILISK_ENGINE_SOURCES})
target_link_libraries(basilisk_engine PUBLIC basilisk_board PRIVATE fathom)

# The same library with each recursive call of the kernel logged
# (src/search_child_log.h), for the test that pins the node type every call
# passes. Test-only: nothing that ships links it.
add_library(basilisk_engine_child_log STATIC ${BASILISK_ENGINE_SOURCES})
target_link_libraries(basilisk_engine_child_log PUBLIC basilisk_board PRIVATE fathom)
target_compile_definitions(basilisk_engine_child_log PUBLIC BASILISK_CHILD_LOG)

# The name a build reports. Development builds read Stockfish's form,
# `Basilisk dev-<commit date>-<hash>`, from a header regenerated at every build,
# so a commit made without reconfiguring never leaves a stale name.
# BASILISK_DEV_ID fixes that part of the name, for byte-identity comparisons.
set(BASILISK_DEV_ID "" CACHE STRING "Fixed development id (<date>-<hash>) in place of git's; empty reads git")
# The git that checked the tree out. On Windows that is Git for Windows, looked
# for first: an MSYS2 shell's own git reads a CRLF working copy over an LF
# index as modified, and a build shell may have no git on its PATH at all.
if(CMAKE_HOST_WIN32)
    find_program(BASILISK_GIT NAMES git
        PATHS "$ENV{ProgramW6432}/Git/cmd" "$ENV{ProgramFiles}/Git/cmd" "C:/Program Files/Git/cmd"
        NO_DEFAULT_PATH)
endif()
if(NOT BASILISK_GIT)
    find_package(Git QUIET)
    set(BASILISK_GIT "${GIT_EXECUTABLE}")
endif()
set(_basilisk_version_header "${CMAKE_CURRENT_BINARY_DIR}/generated/basilisk_git_version.h")
add_custom_target(basilisk_git_version
    COMMAND "${CMAKE_COMMAND}" -DSRC_DIR=${CMAKE_CURRENT_SOURCE_DIR} -DOUT=${_basilisk_version_header}
            -DDEV_ID=${BASILISK_DEV_ID} -DGIT=${BASILISK_GIT} -P "${CMAKE_CURRENT_SOURCE_DIR}/cmake/git-version.cmake"
    BYPRODUCTS "${_basilisk_version_header}"
    COMMENT "Reading the commit a development build names"
    VERBATIM
)
add_library(basilisk_version STATIC src/version.cpp)
add_dependencies(basilisk_version basilisk_git_version)
target_include_directories(basilisk_version PRIVATE "${CMAKE_CURRENT_BINARY_DIR}/generated")
target_link_libraries(basilisk_version PUBLIC basilisk_board)

# ---------------------------------------------------------------------------
# Executables
# ---------------------------------------------------------------------------
add_library(basilisk_launcher OBJECT src/main.cpp)
target_include_directories(basilisk_launcher PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/src)

add_executable(basilisk
    $<TARGET_OBJECTS:basilisk_launcher>
    src/engine_entry.cpp
    src/bench.cpp
    src/wac.cpp
    src/engine.cpp
    src/parameters.cpp
    src/uci_protocol.cpp
)
target_link_libraries(basilisk PRIVATE basilisk_engine basilisk_version)

# ---------------------------------------------------------------------------
# Board performance benchmark
# ---------------------------------------------------------------------------
add_executable(board_performance_test tests/board_performance.cpp)
target_link_libraries(board_performance_test PRIVATE basilisk_board)
# Each board primitive timed alone on frozen game positions
# (tools/diag/board_micro_run.py runs it).
add_executable(board_micro_bench tests/board_micro.cpp)
target_link_libraries(board_micro_bench PRIVATE basilisk_engine)
# Replays a recorded search's board operations on one Board, the production
# board, untraced (tools/diag/board_replay_run.py times it).
add_executable(board_replay tests/board_replay.cpp)
target_link_libraries(board_replay PRIVATE ${_board_replay_board})

# ---------------------------------------------------------------------------
# Board correctness tests
# ---------------------------------------------------------------------------
add_executable(test_board tests/test_board.cpp)
target_link_libraries(test_board PRIVATE basilisk_board)
# The board against python-chess's oracle files in tests/data.
add_executable(test_board_v2 tests/test_board_v2.cpp)
target_link_libraries(test_board_v2 PRIVATE basilisk_board)

# ---------------------------------------------------------------------------
# Move encoding / decoding tests
# ---------------------------------------------------------------------------
add_executable(test_move tests/test_move.cpp)
target_link_libraries(test_move PRIVATE basilisk_board)

# 8.7.10: baked magic bitboard coverage (0 startup search fallbacks)
add_executable(test_magics tests/test_magics.cpp)
target_link_libraries(test_magics PRIVATE basilisk_board)

# ---------------------------------------------------------------------------
# Transposition table tests (TT is header-only)
# ---------------------------------------------------------------------------
add_executable(test_tt tests/test_tt.cpp)
target_link_libraries(test_tt PRIVATE basilisk_board)

add_executable(test_fatal_report tests/test_fatal_report.cpp)
target_include_directories(test_fatal_report PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/src)

# ---------------------------------------------------------------------------
# Evaluator tests
# ---------------------------------------------------------------------------
add_executable(test_eval tests/test_eval_rebuild.cpp src/bench.cpp src/wac.cpp)
target_compile_definitions(test_eval PRIVATE
    BASILISK_TEST_FIXTURE_DIR="${CMAKE_CURRENT_SOURCE_DIR}/tests/fixtures")
target_link_libraries(test_eval PRIVATE basilisk_engine)

# The evaluation's tune options (src/eval_structure.h): only a Tune build has
# them. The C.6.1 packet's Amendment 1, A1.4 and A1.8.
if(TUNE)
    add_executable(test_eval_tune tests/test_eval_tune.cpp)
    target_compile_definitions(test_eval_tune PRIVATE
        BASILISK_SOURCE_DIR="${CMAKE_CURRENT_SOURCE_DIR}")
    target_link_libraries(test_eval_tune PRIVATE basilisk_engine)
endif()

# ---------------------------------------------------------------------------
# WAC tactical-suite tests (parse/matcher correctness + solved-count floor)
# ---------------------------------------------------------------------------
add_executable(test_wac tests/test_wac.cpp src/wac.cpp src/parameters.cpp)
target_link_libraries(test_wac PRIVATE basilisk_engine)

# ---------------------------------------------------------------------------
# Invariant / property / differential / fuzz tests (Phase 8.8)
# ---------------------------------------------------------------------------
add_executable(test_invariants tests/test_invariants.cpp)
target_link_libraries(test_invariants PRIVATE basilisk_board)

# The per-node threat producer against a brute-force attacker set
add_executable(test_threats tests/test_threats.cpp)
target_link_libraries(test_threats PRIVATE basilisk_board)

# The selectivity core's tables and picker.
add_executable(test_history_core tests/test_history_core.cpp)
target_link_libraries(test_history_core PRIVATE basilisk_engine)
add_executable(test_win_rate tests/test_win_rate.cpp)
target_link_libraries(test_win_rate PRIVATE basilisk_engine)
add_executable(test_move_picker_core tests/test_move_picker_core.cpp)
target_link_libraries(test_move_picker_core PRIVATE basilisk_engine)
add_executable(test_stack_unwind tests/test_stack_unwind.cpp
               src/parameters.cpp src/bench.cpp src/wac.cpp)
target_link_libraries(test_stack_unwind PRIVATE basilisk_engine)
# Cluster 2's arithmetic and mechanisms.
add_executable(test_b3_proof tests/test_b3_proof.cpp
               src/parameters.cpp src/bench.cpp src/wac.cpp)
target_link_libraries(test_b3_proof PRIVATE basilisk_engine)
# Cluster 3's arithmetic and mechanisms.
add_executable(test_b4_qsearch tests/test_b4_qsearch.cpp
               src/parameters.cpp src/bench.cpp src/wac.cpp)
target_link_libraries(test_b4_qsearch PRIVATE basilisk_engine)
# Cluster 4's arithmetic and mechanisms, and the ply cap.
add_executable(test_b5_root tests/test_b5_root.cpp
               src/parameters.cpp src/bench.cpp src/wac.cpp)
target_link_libraries(test_b5_root PRIVATE basilisk_engine)
# Perft through the search's own pickers, make and unmake.
add_executable(test_search_path tests/test_search_path.cpp)
target_link_libraries(test_search_path PRIVATE basilisk_engine)
# The kernel's present choices, pinned so that a change is a decision.
add_executable(test_kernel_pins tests/test_kernel_pins.cpp
               src/parameters.cpp src/bench.cpp src/wac.cpp)
target_link_libraries(test_kernel_pins PRIVATE basilisk_engine_child_log)
target_compile_definitions(test_kernel_pins PRIVATE
    BASILISK_TEST_GAME_COHORT="${CMAKE_CURRENT_SOURCE_DIR}/tools/diag/game_cohort_v1.epd")

add_executable(test_cpu_features tests/test_cpu_features.cpp)
target_include_directories(test_cpu_features PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/src
    ${CMAKE_CURRENT_SOURCE_DIR}/tests
)

# ---------------------------------------------------------------------------
# Search tests
# ---------------------------------------------------------------------------
add_executable(test_search tests/test_search.cpp src/parameters.cpp src/bench.cpp src/wac.cpp)
target_link_libraries(test_search PRIVATE basilisk_engine)
target_compile_definitions(test_search PRIVATE
    BASILISK_TEST_SYZYGY_FIXTURE_DIR="${CMAKE_CURRENT_SOURCE_DIR}/tests/fixtures/syzygy"
)

# ---------------------------------------------------------------------------
# Engine-level ponder protocol tests
# ---------------------------------------------------------------------------
add_executable(test_engine_ponder
    tests/test_engine_ponder.cpp
    src/engine.cpp
    src/parameters.cpp
    src/bench.cpp
    src/wac.cpp
)
target_link_libraries(test_engine_ponder PRIVATE basilisk_engine)

# ---------------------------------------------------------------------------
# Engine-level threading protocol tests
# ---------------------------------------------------------------------------
add_executable(test_engine_threading
    tests/test_engine_threading.cpp
    src/engine.cpp
    src/parameters.cpp
    src/bench.cpp
    src/wac.cpp
)
target_compile_definitions(test_engine_threading PRIVATE
    BASILISK_TEST_SYZYGY_FIXTURE_DIR="${CMAKE_CURRENT_SOURCE_DIR}/tests/fixtures/syzygy"
)
target_link_libraries(test_engine_threading PRIVATE basilisk_engine)

# ---------------------------------------------------------------------------
# Allocation guard: per-node search code never allocates (a counting global
# operator new over whole searches at two depths, Threads 1 and 4)
# ---------------------------------------------------------------------------
# Not under ThreadSanitizer, whose runtime defines the same operators; the
# guard counts allocations, not races, and runs in every other build.
if(NOT SANITIZE_THREAD)
    add_executable(test_allocation_guard tests/test_allocation_guard.cpp)
    target_link_libraries(test_allocation_guard PRIVATE basilisk_engine)
endif()

# ---------------------------------------------------------------------------
# UCI protocol tests
# ---------------------------------------------------------------------------
add_executable(test_uci_protocol
    tests/test_uci_protocol.cpp
    src/uci_protocol.cpp
    src/parameters.cpp
)
target_link_libraries(test_uci_protocol PRIVATE basilisk_engine basilisk_version)

# ---------------------------------------------------------------------------
# Endgame regression suite (Step 3.5: scale factors + known-endgame knowledge)
# ---------------------------------------------------------------------------
add_executable(test_endgames tests/test_endgames.cpp src/parameters.cpp)
target_link_libraries(test_endgames PRIVATE basilisk_engine)
target_compile_definitions(test_endgames PRIVATE
    BASILISK_TEST_SYZYGY_FIXTURE_DIR="${CMAKE_CURRENT_SOURCE_DIR}/tests/fixtures/syzygy"
)

# The evaluator's hard verdicts against Syzygy WDL (an instrument; its CTest
# reads the bundled fixtures, the full read takes --tables)
add_executable(endgame_verdicts tests/endgame_verdicts.cpp)
target_link_libraries(endgame_verdicts PRIVATE basilisk_engine)
target_compile_definitions(endgame_verdicts PRIVATE
    BASILISK_TEST_SYZYGY_FIXTURE_DIR="${CMAKE_CURRENT_SOURCE_DIR}/tests/fixtures/syzygy"
)

# A digest of every served score over a position file (an instrument: the
# proof that an evaluation restructure moved no score). Its traced twin is
# eval_hash_trace in the TEXEL build.
add_executable(eval_hash tests/eval_hash.cpp)
target_link_libraries(eval_hash PRIVATE basilisk_engine)

# Bishops on one colour against a bare king are a dead draw
add_executable(test_same_colour_bishops tests/test_same_colour_bishops.cpp)
target_link_libraries(test_same_colour_bishops PRIVATE basilisk_engine)

# The root's tablebase ranking after a repetition in the game
add_executable(test_tb_root_rank tests/test_tb_root_rank.cpp)
target_link_libraries(test_tb_root_rank PRIVATE basilisk_engine)
target_compile_definitions(test_tb_root_rank PRIVATE
    BASILISK_TEST_SYZYGY_FIXTURE_DIR="${CMAKE_CURRENT_SOURCE_DIR}/tests/fixtures/syzygy"
)

add_executable(test_native_thread tests/test_native_thread.cpp)
target_link_libraries(test_native_thread PRIVATE basilisk_engine)

include(CTest)
add_test(NAME test_board        COMMAND test_board)
add_test(NAME test_board_v2     COMMAND test_board_v2 ${CMAKE_SOURCE_DIR}/tests/data)
add_test(NAME test_wac          COMMAND test_wac)
add_test(NAME test_invariants   COMMAND test_invariants)
add_test(NAME test_threats      COMMAND test_threats)
add_test(NAME test_history_core     COMMAND test_history_core)
add_test(NAME test_win_rate         COMMAND test_win_rate)
add_test(NAME test_move_picker_core COMMAND test_move_picker_core)
add_test(NAME test_stack_unwind     COMMAND test_stack_unwind)
add_test(NAME test_b3_proof         COMMAND test_b3_proof)
add_test(NAME test_b4_qsearch       COMMAND test_b4_qsearch)
add_test(NAME test_b5_root          COMMAND test_b5_root ${CMAKE_SOURCE_DIR}/tools/diag/suite_v2.epd)
add_test(NAME test_search_path      COMMAND test_search_path)
# The microbenchmark's preflight alone: its work is repeatable and the
# search's path finds the board's perft.
add_test(NAME board_micro_preflight COMMAND board_micro_bench
         ${CMAKE_SOURCE_DIR}/tests/data/board_micro_positions.fen --preflight-only)
# A trace tree records one search and replays it: every recorded result is
# reproduced, and a planted wrong answer of each kind is caught.
if(BASILISK_BOARD_TRACE)
    add_test(NAME board_replay_verify
             COMMAND ${CMAKE_COMMAND} "-DENGINE=$<TARGET_FILE:basilisk>"
                     "-DREPLAY=$<TARGET_FILE:board_replay>" "-DWORK=${CMAKE_CURRENT_BINARY_DIR}"
                     -P ${CMAKE_CURRENT_SOURCE_DIR}/tests/board_replay_check.cmake)
endif()
add_test(NAME test_kernel_pins      COMMAND test_kernel_pins)
add_test(NAME test_cpu_features COMMAND test_cpu_features)
add_test(NAME test_move         COMMAND test_move)
add_test(NAME test_magics       COMMAND test_magics)
add_test(NAME test_tt           COMMAND test_tt)
add_test(NAME test_eval         COMMAND test_eval)
if(TUNE)
    add_test(NAME test_eval_tune COMMAND test_eval_tune)
endif()
add_test(NAME test_search       COMMAND test_search)
add_test(NAME test_engine_ponder COMMAND test_engine_ponder)
add_test(NAME test_engine_threading COMMAND test_engine_threading)
if(NOT SANITIZE_THREAD)
    add_test(NAME test_allocation_guard COMMAND test_allocation_guard)
endif()
add_test(NAME test_uci_protocol COMMAND test_uci_protocol)
add_test(NAME test_endgames     COMMAND test_endgames
         ${CMAKE_CURRENT_SOURCE_DIR}/tests/endgames.epd)

# Search-strength floors: deterministic, but they measure strength rather than
# correctness, and an unoptimised build only reproduces the same numbers far
# more slowly. `ctest -LE strength` runs the correctness tests alone.
add_test(NAME test_wac_floor COMMAND test_wac --floor)
add_test(NAME test_endgame_conversion COMMAND test_endgames --conversion)
set_tests_properties(test_wac_floor test_endgame_conversion PROPERTIES LABELS strength)

# The engine as a process: command-line arguments run one command and exit.
function(basilisk_cli_test name code regex)
    add_test(NAME ${name}
             COMMAND ${CMAKE_COMMAND} "-DEXE=$<TARGET_FILE:basilisk>" "-DARGS=${ARGN}"
                     "-DEXPECT_CODE=${code}" "-DREGEX=${regex}"
                     -P ${CMAKE_CURRENT_SOURCE_DIR}/tests/cli_check.cmake)
endfunction()
basilisk_cli_test(cli_bench 0 "Nodes searched *: *[0-9]+" bench 3)
basilisk_cli_test(cli_go_runs_to_its_depth 0 "info depth 4 .*bestmove [a-h][1-8][a-h][1-8]" go depth 4)
basilisk_cli_test(cli_help 0 "UCI chess engine.*bench .depth. .repeats." help)
basilisk_cli_test(cli_unknown_exits_2 2 "Unknown command: 'frobnicate'" frobnicate)
# Hash above the machine's physical memory is refused at parse time, and
# announced for each setoption that sends it.
add_test(NAME uci_hash_above_machine_limit
         COMMAND ${CMAKE_COMMAND} "-DEXE=$<TARGET_FILE:basilisk>" "-DWORK=${CMAKE_CURRENT_BINARY_DIR}"
                 -P ${CMAKE_CURRENT_SOURCE_DIR}/tests/hash_limit_check.cmake)
# The engine as a process over UCI: lifecycle and protocol contracts
# (tests/uci_process_check.py). A case given --expect-defect is a known
# defect awaiting its repair: it passes only while it reproduces the defect,
# and the repair's commit moves it to the first list.
find_package(Python3 3.8 REQUIRED COMPONENTS Interpreter)
function(basilisk_uci_test case)
    add_test(NAME uci_${case}
             COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/uci_process_check.py
                     $<TARGET_FILE:basilisk> ${case}
                     --fixtures ${CMAKE_CURRENT_SOURCE_DIR}/tests/fixtures/syzygy ${ARGN})
    set_tests_properties(uci_${case} PROPERTIES TIMEOUT 600)
endfunction()
function(basilisk_known_defect name)
    set_tests_properties(${name} PROPERTIES LABELS known-defect
                         PASS_REGULAR_EXPRESSION "KNOWN DEFECT REPRODUCED")
endfunction()
if(TUNE)
    foreach(case reuse box)
        add_test(NAME eval_tune_${case}
                 COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/eval_tune_process_check.py
                         $<TARGET_FILE:basilisk> ${case})
        set_tests_properties(eval_tune_${case} PROPERTIES TIMEOUT 900)
    endforeach()
endif()
foreach(case lifecycle_guards new_game_resets multipv_stopped tablebase_threads fuzz
             whitespace hash_rounding_notice syzygy_path_retry fathom_unmappable_table
             syzygy_non_ascii_path bench_stop wac_stop bench_quit closed_stdout
             seldepth_qsearch ponderhit_game_ply depth_limit_threads
             clock_zero bare_go go_mate abort_sweep)
    basilisk_uci_test(${case})
endforeach()
add_test(NAME test_tb_root_rank COMMAND test_tb_root_rank)
add_test(NAME test_native_thread COMMAND test_native_thread)
# The negative control: the same stack on a std::thread overflows where the
# platform's default for a second thread is smaller (Windows' 1 MiB reserve
# outside a sanitizer build, which reserves 8 MB; macOS's 512 KB).
if((WIN32 AND NOT SANITIZE) OR APPLE)
    add_test(NAME test_native_thread_control
             COMMAND ${CMAKE_COMMAND} "-DEXE=$<TARGET_FILE:test_native_thread>" "-DARGS=--std-thread"
                     -P ${CMAKE_CURRENT_SOURCE_DIR}/tests/expect_failure.cmake)
endif()
# The evaluator's hard verdicts on a seeded sample of each fixture class,
# compared line for line with their reading at B.9.3; exit status 1 while
# any site is over the line. A repair updates the golden file. The reading
# is the rebuilt evaluation's (C.3.2): the same sites, moved by the sign of
# its layer's score and by its rule at a score of 0. The relational tables
# move the scores that choose the rook endings' rules, so their arm has its own.
set(_verdicts_golden ${CMAKE_CURRENT_SOURCE_DIR}/tests/data/endgame_verdicts_golden_rebuild.txt)
if(EVAL_RELATIONAL)
    set(_verdicts_golden ${CMAKE_CURRENT_SOURCE_DIR}/tests/data/endgame_verdicts_golden_relational.txt)
endif()
add_test(NAME endgame_verdicts_fixtures
         COMMAND ${CMAKE_COMMAND} "-DEXE=$<TARGET_FILE:endgame_verdicts>"
                 "-DARGS=--tables;fixtures;--threads;1;--random;20000;--golden;KPvK;KQvK;KNNvK;KBNvK;KBvKB;KNvKN;KPPvK;KRvKR;KRvKB"
                 "-DEXPECT_CODE=1" "-DGOLDEN=${_verdicts_golden}"
                 -P ${CMAKE_CURRENT_SOURCE_DIR}/tests/output_check.cmake)
set_tests_properties(endgame_verdicts_fixtures PROPERTIES TIMEOUT 600)
add_test(NAME test_same_colour_bishops COMMAND test_same_colour_bishops)
# An exception escaping a non-UCI thread is reported on stdout, then exit 1.
add_test(NAME fatal_report_from_a_thread
         COMMAND ${CMAKE_COMMAND} "-DEXE=$<TARGET_FILE:test_fatal_report>" "-DARGS="
                 "-DEXPECT_CODE=1"
                 "-DREGEX=info string CRITICAL ERROR: unhandled exception: probe from a helper thread; exiting."
                 -P ${CMAKE_CURRENT_SOURCE_DIR}/tests/cli_check.cmake)

# board_performance_test is a standalone benchmark — build it but do not
# register it with CTest so that a plain `ctest` run stays fast and clean.
# Run it manually:  ./build/release/board_performance_test

# ---------------------------------------------------------------------------
# Compiler flags (applied to all targets)
# ---------------------------------------------------------------------------
# A configure that names no tier and leaves PORTABLE_BUILD unset (a person
# building for this machine) builds this CPU's tier, by the universal
# binary's rule (src/cpu_detect.h, probed by cmake/probe_cpu.cpp), with the
# release's fixed flags: the code the download runs here, which read 1.0%
# faster than -march=native on a Zen 3 (BAS-P22). NATIVE=ON builds with
# -march=native instead, with PEXT where it is fast. Decided at the first
# configure; naming a tier, or setting PORTABLE_BUILD as the tooling does,
# skips the probe.
option(NATIVE "Build for this machine with -march=native instead of its tier's fixed flags" OFF)
set(_basilisk_pext_default OFF)
set(_basilisk_avx2_default OFF)
set(_basilisk_sse41_popcnt_default OFF)
if(NOT DEFINED CACHE{PORTABLE_BUILD} AND NOT DEFINED CACHE{USE_PEXT} AND NOT DEFINED CACHE{USE_AVX2}
   AND NOT DEFINED CACHE{USE_SSE41_POPCNT} AND NOT BASILISK_UNIVERSAL AND NOT BASILISK_UNIVERSAL_TIER
   AND NOT CMAKE_CROSSCOMPILING AND CMAKE_SYSTEM_PROCESSOR MATCHES "x86_64|AMD64|amd64")
    try_run(_basilisk_probe_run _basilisk_probe_compile
        "${CMAKE_BINARY_DIR}/probe_cpu" "${CMAKE_CURRENT_SOURCE_DIR}/cmake/probe_cpu.cpp"
        CMAKE_FLAGS "-DINCLUDE_DIRECTORIES=${CMAKE_CURRENT_SOURCE_DIR}/src"
        CXX_STANDARD 23
        RUN_OUTPUT_VARIABLE _basilisk_probe_tier)
    if(NOT _basilisk_probe_compile OR NOT _basilisk_probe_run EQUAL 0)
        set(_basilisk_probe_tier "base")
    endif()
    if(_basilisk_probe_tier STREQUAL "pext")
        set(_basilisk_pext_default ON)
    elseif(NOT NATIVE AND _basilisk_probe_tier STREQUAL "avx2")
        set(_basilisk_avx2_default ON)
    elseif(NOT NATIVE AND _basilisk_probe_tier STREQUAL "sse41-popcnt")
        set(_basilisk_sse41_popcnt_default ON)
    endif()
    if(NATIVE)
        message(STATUS "This CPU's tier: ${_basilisk_probe_tier}; building with -march=native, USE_PEXT ${_basilisk_pext_default}")
    else()
        message(STATUS "This CPU's tier: ${_basilisk_probe_tier}; building it with the release's flags")
    endif()
endif()
if(NATIVE)
    set(_basilisk_portable_default OFF)
else()
    set(_basilisk_portable_default ON)
endif()
option(PORTABLE_BUILD "Build without -march=native: the release's fixed flags for the chosen tier" ${_basilisk_portable_default})
if(NATIVE AND PORTABLE_BUILD)
    message(FATAL_ERROR "NATIVE=ON builds with -march=native; it contradicts PORTABLE_BUILD=ON")
endif()
option(TUNE "Expose search constants as UCI spin options for SPSA tuning (sets BASILISK_TUNE)" OFF)
option(DIAGNOSTIC "Expose diagnostics without the tunable parameter surface (sets BASILISK_DIAGNOSTIC)" OFF)
option(ABLATION "Expose the matched evaluation-ablation instrument (sets BASILISK_ABLATION)" OFF)
# Cluster umbrellas (PROCESS, Cluster delivery shape): a Boolean option that
# compiles one search cluster in. It defaults OFF until the cluster passes its
# gate, then ON; OFF then reproduces the previous fingerprint and stays
# compilable, unmaintained, until it is deleted. Clusters 2, 3 and 4 and the
# coloured histories passed their gates, and their OFF arms are gone.
# EVAL_RELATIONAL compiles in the evaluation's relational tables
# (src/eval_rb_relational.h) and their slots (sets BASILISK_EVAL_RELATIONAL).
# A final-PGO build of the arm also names it: BASILISK_PGO_ARM_OPTION and
# BASILISK_PGO_ARM_STATE carry it to the child builds, and the pgo target
# refuses a tree whose two settings disagree.
option(EVAL_RELATIONAL "Evaluate the relational tables (sets BASILISK_EVAL_RELATIONAL)" OFF)
if(EVAL_RELATIONAL)
    add_compile_definitions(BASILISK_EVAL_RELATIONAL)
endif()
# LITERAL_SCREEN is B.6.7's screen of the kernel's literals: on a Tune build it
# advertises each entry of src/kernel_literals.h as a UCI option (sets
# BASILISK_LITERAL_SCREEN). Every other build reads them as compile-time constants.
option(LITERAL_SCREEN "Advertise the kernel's literals as UCI options on a Tune build (sets BASILISK_LITERAL_SCREEN)" OFF)
option(PROFILE_SYMBOLS "Emit line tables with inline records in Release builds for the sampling profiler; code generation is unchanged" OFF)
set(BASILISK_PGO_ARM_OPTION "" CACHE STRING "Boolean CMake option identifying an umbrella arm in PGO child builds")
set(BASILISK_PGO_ARM_STATE "OFF" CACHE STRING "Value for BASILISK_PGO_ARM_OPTION in PGO child builds")
# Warnings are only a signal if something enforces them. The tree builds clean
# under -Wall -Wextra -Wpedantic -Wshadow -Wconversion, and -Wconversion in
# particular catches real defects, so the default is to fail on any warning.
# It stays an OPTION because a newer compiler can invent a warning this tree has
# not seen: -DWARNINGS_AS_ERRORS=OFF unblocks a build without editing this file
# or weakening the flag set.
option(WARNINGS_AS_ERRORS "Treat compiler warnings as errors" ON)
option(TEXEL "Build Texel trace+tuner target basilisk-texel (sets TEXEL_TRACE; implies BASILISK_TUNE)" OFF)
option(BASILISK_UNIVERSAL_TIER "Build one tier of the universal x86-64 binary: keep the engine link's LTO output and name the tier at start-up" OFF)
option(BASILISK_UNIVERSAL "Configure the universal x86-64 binary: its dispatcher, its tier builds and the final link (target universal)" OFF)

option(USE_PEXT "Use BMI2 PEXT instruction for magic bitboards (requires Haswell+)" ${_basilisk_pext_default})
option(USE_AVX2 "Build for x86-64 CPUs with AVX2" ${_basilisk_avx2_default})
option(USE_SSE41_POPCNT "Build for x86-64 CPUs with SSE4.1 and POPCNT" ${_basilisk_sse41_popcnt_default})

set(_basilisk_isa_count 0)
foreach(_isa USE_PEXT USE_AVX2 USE_SSE41_POPCNT)
    if(${_isa})
        math(EXPR _basilisk_isa_count "${_basilisk_isa_count} + 1")
    endif()
endforeach()
if(_basilisk_isa_count GREATER 1)
    message(FATAL_ERROR "USE_PEXT, USE_AVX2 and USE_SSE41_POPCNT are mutually exclusive ISA tiers")
endif()
set(BASILISK_ALIGN_FUNCTIONS "" CACHE STRING "Align every function to this many bytes (-falign-functions); empty keeps the compiler's 16")
set(BASILISK_PGO "OFF" CACHE STRING "Profile-guided optimization phase: OFF, GENERATE, or USE")
set_property(CACHE BASILISK_PGO PROPERTY STRINGS OFF GENERATE USE)
set(BASILISK_PGO_PROFILE_FILE "" CACHE FILEPATH "LLVM/Clang .profdata file for BASILISK_PGO=USE")
set(BASILISK_PGO_PROFILE_DIR "${CMAKE_BINARY_DIR}/pgo" CACHE PATH "GCC profile directory for BASILISK_PGO=GENERATE/USE")
string(TOUPPER "${BASILISK_PGO}" _basilisk_pgo)
if(NOT _basilisk_pgo MATCHES "^(OFF|GENERATE|USE)$")
    message(FATAL_ERROR "BASILISK_PGO must be OFF, GENERATE, or USE")
endif()

# ---------------------------------------------------------------------------
# Texel trace-based eval tuner (separate target; never in _ALL_TARGETS)
# TEXEL_TRACE is defined only here — eval.cpp is recompiled with a fresh TU.
# ---------------------------------------------------------------------------
if(TEXEL)
    add_executable(basilisk-texel
        tools/texel/tuner.cpp
        src/eval.cpp
    )
    target_link_libraries(basilisk-texel PRIVATE basilisk_board)
    target_compile_definitions(basilisk-texel PRIVATE TEXEL_TRACE BASILISK_TUNE)
    if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
        target_compile_options(basilisk-texel PRIVATE
            -Wall -Wextra -Wpedantic -Wshadow -Wconversion -Wno-unused-parameter
            $<$<BOOL:${WARNINGS_AS_ERRORS}>:-Werror>
            $<$<CONFIG:Release>:-O3>
            $<$<AND:$<CONFIG:Release>,$<NOT:$<BOOL:${PORTABLE_BUILD}>>>:-march=native>
            $<$<CONFIG:Debug>:-O0 -g3>
        )
    endif()
    if(USE_PEXT)
        target_compile_definitions(basilisk-texel PRIVATE USE_PEXT)
        target_compile_options(basilisk-texel PRIVATE
            -mavx2 -msse4.1 -mpopcnt -mbmi -mbmi2 -mlzcnt)
    endif()
    # The evaluation digest over the traced evaluator, the trace slots included.
    add_executable(eval_hash_trace
        tests/eval_hash.cpp
        src/eval.cpp
    )
    target_link_libraries(eval_hash_trace PRIVATE basilisk_board)
    target_compile_definitions(eval_hash_trace PRIVATE TEXEL_TRACE BASILISK_TUNE)
    if(USE_PEXT)
        target_compile_definitions(eval_hash_trace PRIVATE USE_PEXT)
        target_compile_options(eval_hash_trace PRIVATE
            -mavx2 -msse4.1 -mpopcnt -mbmi -mbmi2 -mlzcnt)
    endif()
    message(STATUS "TEXEL build: basilisk-texel enabled (TEXEL_TRACE + BASILISK_TUNE defined)")
endif()

# Every target that must receive the project's warning flags, feature defines
# (USE_PEXT / BASILISK_TUNE), static linking and — decisively — the sanitizer
# flags from the `debug` preset.
#
# 8.6.2b: test_wac and test_invariants were MISSING from this list, so they
# compiled against sanitized libraries without -fsanitize themselves and the
# whole `debug` preset failed to LINK (~150 undefined __asan_*/__ubsan_*
# symbols each). The ASan/UBSan gate was therefore unbuildable — and had been
# since those targets were added. Anything omitted here is silently exempt from
# every project-wide guarantee, so keep this list exhaustive.
set(_ALL_TARGETS
    basilisk_board basilisk_engine basilisk_launcher basilisk_version
    basilisk board_performance_test board_micro_bench board_replay
    test_board test_board_v2 test_move test_tt test_fatal_report test_eval test_search test_engine_ponder test_engine_threading test_allocation_guard test_uci_protocol test_cpu_features
    test_endgames test_tb_root_rank test_native_thread endgame_verdicts eval_hash test_same_colour_bishops test_wac test_invariants test_magics test_threats
    test_history_core test_win_rate test_move_picker_core test_stack_unwind test_b3_proof test_b4_qsearch test_b5_root
    basilisk_engine_child_log test_search_path test_kernel_pins
)
if(SANITIZE_THREAD)
    list(REMOVE_ITEM _ALL_TARGETS test_allocation_guard)
endif()
if(TUNE)
    list(APPEND _ALL_TARGETS test_eval_tune)
endif()
if(BASILISK_BOARD_TRACE)
    list(APPEND _ALL_TARGETS basilisk_board_untraced)
endif()

# Fathom is part of the shipped executable and must obey its ISA contract, but
# remains outside _ALL_TARGETS because third-party warning/sanitizer policy is
# intentionally configured separately above.
set(_ISA_TARGETS ${_ALL_TARGETS} fathom)

if(TUNE)
    foreach(_tgt IN LISTS _ALL_TARGETS)
        target_compile_definitions(${_tgt} PRIVATE BASILISK_TUNE)
    endforeach()
    message(STATUS "TUNE build: search constants exposed as UCI options (BASILISK_TUNE defined)")
endif()

if(DIAGNOSTIC)
    foreach(_tgt IN LISTS _ALL_TARGETS)
        target_compile_definitions(${_tgt} PRIVATE BASILISK_DIAGNOSTIC)
    endforeach()
    message(STATUS "DIAGNOSTIC build: diagnostic UCI options exposed (BASILISK_DIAGNOSTIC defined)")
endif()

if(ABLATION)
    foreach(_tgt IN LISTS _ALL_TARGETS)
        target_compile_definitions(${_tgt} PRIVATE BASILISK_ABLATION)
    endforeach()
    message(STATUS "ABLATION build: matched EvalAblationMask UCI option exposed (BASILISK_ABLATION defined)")
endif()

if(LITERAL_SCREEN)
    if(NOT TUNE)
        message(FATAL_ERROR "LITERAL_SCREEN needs TUNE: the literals are advertised beside the search options")
    endif()
    foreach(_tgt IN LISTS _ALL_TARGETS)
        target_compile_definitions(${_tgt} PRIVATE BASILISK_LITERAL_SCREEN)
    endforeach()
    message(STATUS "LITERAL_SCREEN build: the kernel's literals are UCI options (BASILISK_LITERAL_SCREEN defined)")
endif()

if(TUNE)
    if(DIAGNOSTIC)
        message(FATAL_ERROR "TUNE, DIAGNOSTIC and ABLATION are distinct build flavors; select at most one")
    endif()
    if(ABLATION)
        message(FATAL_ERROR "TUNE, DIAGNOSTIC and ABLATION are distinct build flavors; select at most one")
    endif()
endif()
if(DIAGNOSTIC)
    if(ABLATION)
        message(FATAL_ERROR "TUNE, DIAGNOSTIC and ABLATION are distinct build flavors; select at most one")
    endif()
endif()

if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
    foreach(_tgt IN LISTS _ALL_TARGETS)
        target_compile_options(${_tgt} PRIVATE
            -Wall
            -Wextra
            -Wpedantic
            -Wshadow
            -Wconversion
            -Wno-unused-parameter
            $<$<BOOL:${WARNINGS_AS_ERRORS}>:-Werror>
            $<$<CONFIG:Release>:-O3>
            $<$<AND:$<CONFIG:Release>,$<NOT:$<BOOL:${PORTABLE_BUILD}>>>:-march=native>
            # Line tables with inline records only: .text, .rdata and .data
            # stay byte-identical to a build without them.
            $<$<AND:$<CONFIG:Release>,$<BOOL:${PROFILE_SYMBOLS}>>:-gline-tables-only>
            $<$<CONFIG:RelWithDebInfo>:-O2 -g>
            $<$<AND:$<CONFIG:RelWithDebInfo>,$<NOT:$<BOOL:${PORTABLE_BUILD}>>>:-march=native>
            $<$<CONFIG:Debug>:-O0 -g3>
        )
        target_link_options(${_tgt} PRIVATE
            $<$<CONFIG:Debug>:-g3>
        )
    endforeach()
    if(PORTABLE_BUILD)
        message(STATUS "Portable build enabled: omitting -march=native")
    endif()
    # A portable build is the x86-64 baseline plus its tier's flags, never the
    # compiler's own default: ubuntu-26.04's GCC 15 targets AVX, BMI and POPCNT
    # with no -march given. Pinned only where the default is above the
    # baseline, so a compiler that targets it already builds as before.
    if(PORTABLE_BUILD AND CMAKE_SYSTEM_PROCESSOR MATCHES "x86_64|AMD64|amd64")
        include(CheckCXXSourceCompiles)
        check_cxx_source_compiles("
#if defined(__SSE4_1__) || defined(__POPCNT__) || defined(__AVX__) || defined(__BMI__) || defined(__LZCNT__)
#error the default target is above the x86-64 baseline
#endif
int main() { return 0; }" _basilisk_default_is_baseline)
        if(NOT _basilisk_default_is_baseline)
            foreach(_tgt IN LISTS _ISA_TARGETS)
                target_compile_options(${_tgt} PRIVATE -march=x86-64 -mtune=generic)
            endforeach()
            message(STATUS "The compiler's default target is above the x86-64 baseline: -march=x86-64")
        endif()
    endif()
    if(SANITIZE)
        foreach(_tgt IN LISTS _ALL_TARGETS)
            target_compile_options(${_tgt} PRIVATE -fsanitize=address,undefined)
            target_link_options(${_tgt} PRIVATE -fsanitize=address,undefined)
            # An unoptimised, instrumented search frame is about ten times a
            # release one (some 15 KB a ply against 1.4 KB), and the tests
            # search on the main thread. Windows reserves 1 MB for it where
            # Linux, which runs the CI sanitizer job, gives 8 MB: reserve
            # the same 8 MB here so a deep line does not overflow only on
            # this platform.
            if(WIN32)
                target_link_options(${_tgt} PRIVATE -Wl,--stack,8388608)
            endif()
        endforeach()
    endif()
    # ThreadSanitizer, CI's tsan cell: an unintended race in the pool, the
    # counters or the stop path. It cannot be combined with AddressSanitizer,
    # so it is a build of its own. The table's tolerated incoherence (BAS-C05)
    # is between atomic words, which ThreadSanitizer does not report, so no
    # suppression is needed.
    if(SANITIZE_THREAD)
        if(SANITIZE)
            message(FATAL_ERROR "SANITIZE_THREAD and SANITIZE cannot be combined")
        endif()
        foreach(_tgt IN LISTS _ALL_TARGETS)
            target_compile_options(${_tgt} PRIVATE -fsanitize=thread)
            target_link_options(${_tgt} PRIVATE -fsanitize=thread)
        endforeach()
    endif()
    # The standard library's own bounds checks where speed does not matter:
    # libc++'s debug hardening and libstdc++'s assertions, in Debug and
    # sanitizer builds. Neither changes the library's ABI.
    foreach(_tgt IN LISTS _ALL_TARGETS)
        if(SANITIZE)
            target_compile_definitions(${_tgt} PRIVATE
                _LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_DEBUG _GLIBCXX_ASSERTIONS)
        else()
            target_compile_definitions(${_tgt} PRIVATE
                $<$<CONFIG:Debug>:_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_DEBUG>
                $<$<CONFIG:Debug>:_GLIBCXX_ASSERTIONS>)
        endif()
    endforeach()

endif()

# Function alignment. A function's alignment decides where its loops fall in
# cache lines and decoded-instruction windows. The default 16 leaves that to
# what the linker places before the function, so one function moved by 16
# bytes shifts everything after it: a universal binary's tier, relinked
# beside two others, lost 0.58% that way with byte-identical code (BAS-P20).
if(BASILISK_ALIGN_FUNCTIONS)
    if(NOT BASILISK_ALIGN_FUNCTIONS MATCHES "^(16|32|64|128)$")
        message(FATAL_ERROR "BASILISK_ALIGN_FUNCTIONS must be 16, 32, 64 or 128")
    endif()
    if(NOT CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
        message(FATAL_ERROR "BASILISK_ALIGN_FUNCTIONS needs GCC or Clang")
    endif()
    set(_basilisk_align_options -falign-functions=${BASILISK_ALIGN_FUNCTIONS})
    # GCC leaves out of -falign-functions every function it optimises for
    # size, which under PGO is every function the training run never entered:
    # about two thirds of a universal tier's. -fmin-function-alignment
    # (GCC 14) aligns them all, as Clang does.
    if(CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
        include(CheckCXXCompilerFlag)
        check_cxx_compiler_flag(-fmin-function-alignment=${BASILISK_ALIGN_FUNCTIONS} _basilisk_min_alignment)
        if(_basilisk_min_alignment)
            list(APPEND _basilisk_align_options -fmin-function-alignment=${BASILISK_ALIGN_FUNCTIONS})
        elseif(BASILISK_UNIVERSAL OR BASILISK_UNIVERSAL_TIER)
            message(FATAL_ERROR "The universal binary aligns every function: GCC 14 or later "
                                "(-fmin-function-alignment)")
        endif()
    endif()
    foreach(_tgt IN LISTS _ALL_TARGETS)
        target_compile_options(${_tgt} PRIVATE ${_basilisk_align_options})
    endforeach()
    message(STATUS "Function alignment: ${BASILISK_ALIGN_FUNCTIONS} bytes")
endif()

# ---------------------------------------------------------------------------
# Link-time optimisation (Release only)
# ---------------------------------------------------------------------------
include(CheckIPOSupported)
check_ipo_supported(RESULT _lto_ok OUTPUT _lto_msg)
# Clang's IPO is ThinLTO; FULL_LTO links the whole program as one module,
# which read +3.23% on bench and +2.56% on the game cohort (BAS-P43).
option(FULL_LTO "Link Clang Release builds with full LTO instead of ThinLTO" ON)
if(_lto_ok AND FULL_LTO AND CMAKE_CXX_COMPILER_ID MATCHES "Clang")
    set(CMAKE_CXX_COMPILE_OPTIONS_IPO -flto=full)
    set(CMAKE_CXX_LINK_OPTIONS_IPO -flto=full)
    set(CMAKE_C_COMPILE_OPTIONS_IPO -flto=full)
    set(CMAKE_C_LINK_OPTIONS_IPO -flto=full)
endif()
# With full LTO: a higher inline threshold at the compile and at the link,
# and ext-tsp block placement at the link, Stockfish's build (+0.92% on bench
# and +0.66% on the game cohort over full LTO alone, BAS-P44).
# The link takes the LTO options in its own spelling: Apple's ld64 as -mllvm,
# MinGW's lld as --mllvm=, and an ELF link (GNU ld with Clang's plugin, or
# lld) as -plugin-opt=. Only a target that links with LTO gets them: the
# instrumented PGO build links without, and GNU ld has no plugin to take them.
if(_lto_ok AND FULL_LTO AND CMAKE_CXX_COMPILER_ID MATCHES "Clang")
    if(APPLE)
        set(_basilisk_lto_link_options "-Wl$<COMMA>-mllvm$<COMMA>-inline-threshold=500"
                                       "-Wl$<COMMA>-mllvm$<COMMA>-enable-ext-tsp-block-placement=1")
    elseif(WIN32)
        set(_basilisk_lto_link_options "-Wl$<COMMA>--mllvm=-inline-threshold=500"
                                       "-Wl$<COMMA>--mllvm=-enable-ext-tsp-block-placement=1")
    else()
        set(_basilisk_lto_link_options "-Wl$<COMMA>-plugin-opt=-inline-threshold=500"
                                       "-Wl$<COMMA>-plugin-opt=-enable-ext-tsp-block-placement=1")
    endif()
    foreach(_tgt IN LISTS _ALL_TARGETS)
        target_compile_options(${_tgt} PRIVATE "SHELL:-mllvm -inline-threshold=500")
        foreach(_opt IN LISTS _basilisk_lto_link_options)
            target_link_options(${_tgt} PRIVATE
                "$<$<AND:$<CONFIG:Release>,$<BOOL:$<TARGET_PROPERTY:INTERPROCEDURAL_OPTIMIZATION_RELEASE>>>:${_opt}>")
        endforeach()
    endforeach()
endif()
if(_lto_ok)
    foreach(_tgt IN LISTS _ALL_TARGETS)
        set_property(TARGET ${_tgt} PROPERTY INTERPROCEDURAL_OPTIMIZATION_RELEASE TRUE)
    endforeach()
    # basilisk-texel links basilisk_board, whose objects are LTO bitcode
    # here, so it must link with LTO as well.
    if(TEXEL)
        set_property(TARGET basilisk-texel eval_hash_trace PROPERTY INTERPROCEDURAL_OPTIMIZATION_RELEASE TRUE)
    endif()
else()
    message(STATUS "LTO not supported: ${_lto_msg}")
endif()

# ---------------------------------------------------------------------------
# Profile-guided optimisation
# ---------------------------------------------------------------------------
# Clang's PGO instruments the front end's AST by default; IR_PGO instruments
# the optimiser's IR instead (-fprofile-generate / -fprofile-use).
option(IR_PGO "Clang PGO at the IR level instead of the front end's" OFF)
function(_basilisk_apply_pgo _target)
    if(_basilisk_pgo STREQUAL "GENERATE")
        if(CMAKE_CXX_COMPILER_ID MATCHES "Clang" AND IR_PGO)
            target_compile_options(${_target} PRIVATE $<$<CONFIG:Release>:-fprofile-generate>)
            target_link_options(${_target} PRIVATE $<$<CONFIG:Release>:-fprofile-generate>)
        elseif(CMAKE_CXX_COMPILER_ID MATCHES "Clang")
            target_compile_options(${_target} PRIVATE $<$<CONFIG:Release>:-fprofile-instr-generate>)
            target_link_options(${_target} PRIVATE $<$<CONFIG:Release>:-fprofile-instr-generate>)
        elseif(CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
            target_compile_options(${_target} PRIVATE $<$<CONFIG:Release>:-fprofile-generate=${BASILISK_PGO_PROFILE_DIR}>)
            target_link_options(${_target} PRIVATE $<$<CONFIG:Release>:-fprofile-generate=${BASILISK_PGO_PROFILE_DIR}>)
        else()
            message(FATAL_ERROR "BASILISK_PGO=GENERATE is supported for Clang and GCC builds only")
        endif()

        # Instrumented LTO builds are slower and less portable across toolchains;
        # keep LTO for the final PGO-use build instead.
        set_property(TARGET ${_target} PROPERTY INTERPROCEDURAL_OPTIMIZATION_RELEASE FALSE)
    elseif(_basilisk_pgo STREQUAL "USE")
        if(CMAKE_CXX_COMPILER_ID MATCHES "Clang" AND IR_PGO)
            if(NOT EXISTS "${BASILISK_PGO_PROFILE_FILE}")
                message(FATAL_ERROR "PGO profile file does not exist: ${BASILISK_PGO_PROFILE_FILE}")
            endif()
            target_compile_options(${_target} PRIVATE
                $<$<CONFIG:Release>:-fprofile-use=${BASILISK_PGO_PROFILE_FILE}>
                $<$<CONFIG:Release>:-Wno-profile-instr-unprofiled>
                $<$<CONFIG:Release>:-Wno-profile-instr-out-of-date>
            )
            target_link_options(${_target} PRIVATE $<$<CONFIG:Release>:-fprofile-use=${BASILISK_PGO_PROFILE_FILE}>)
        elseif(CMAKE_CXX_COMPILER_ID MATCHES "Clang")
            if(NOT BASILISK_PGO_PROFILE_FILE)
                message(FATAL_ERROR "BASILISK_PGO=USE with Clang requires BASILISK_PGO_PROFILE_FILE")
            endif()
            if(NOT EXISTS "${BASILISK_PGO_PROFILE_FILE}")
                message(FATAL_ERROR "PGO profile file does not exist: ${BASILISK_PGO_PROFILE_FILE}")
            endif()
            target_compile_options(${_target} PRIVATE
                $<$<CONFIG:Release>:-fprofile-instr-use=${BASILISK_PGO_PROFILE_FILE}>
                $<$<CONFIG:Release>:-Wno-profile-instr-unprofiled>
            )
            target_link_options(${_target} PRIVATE $<$<CONFIG:Release>:-fprofile-instr-use=${BASILISK_PGO_PROFILE_FILE}>)
        elseif(CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
            target_compile_options(${_target} PRIVATE
                $<$<CONFIG:Release>:-fprofile-use=${BASILISK_PGO_PROFILE_DIR}>
                $<$<CONFIG:Release>:-Wno-missing-profile>
            )
            target_link_options(${_target} PRIVATE $<$<CONFIG:Release>:-fprofile-use=${BASILISK_PGO_PROFILE_DIR}>)
        else()
            message(FATAL_ERROR "BASILISK_PGO=USE is supported for Clang and GCC builds only")
        endif()
    endif()
endfunction()

if(NOT _basilisk_pgo STREQUAL "OFF")
    foreach(_tgt IN LISTS _ALL_TARGETS)
        _basilisk_apply_pgo(${_tgt})
    endforeach()
    message(STATUS "PGO phase: ${_basilisk_pgo}")
endif()

# A PGO build must use its own profile. A file the profile does not cover is
# an error, so a build whose kernel silently went untrained fails to build:
# every PGO build, the ordinary one and the gcc-pgo job as well as a universal
# tier (it was the universal tier only until B.9.5).
# Clang: only the five files bench never runs (move formatting, Syzygy probing,
# the search diagnostics, the WAC suite, the physical-memory query behind the
# Hash limit) are expected to have no data. GCC
# writes a profile for every instrumented file the training run links, run or
# not, so a missing one means the profile is not this build's.
if(_basilisk_pgo STREQUAL "USE" AND CMAKE_CXX_COMPILER_ID MATCHES "Clang")
    foreach(_tgt IN LISTS _ALL_TARGETS)
        target_compile_options(${_tgt} PRIVATE $<$<CONFIG:Release>:-Wprofile-instr-unprofiled>)
    endforeach()
    set_source_files_properties(src/move.cpp src/syzygy.cpp src/search_diagnostics.cpp src/wac.cpp
        src/physical_memory.cpp
        PROPERTIES COMPILE_OPTIONS "-Wno-profile-instr-unprofiled")
elseif(_basilisk_pgo STREQUAL "USE" AND CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
    foreach(_tgt IN LISTS _ALL_TARGETS)
        target_compile_options(${_tgt} PRIVATE $<$<CONFIG:Release>:-Werror=missing-profile>)
    endforeach()
endif()

set(_basilisk_dist_dir "${CMAKE_SOURCE_DIR}/build/dist")
_basilisk_dist_stem(_basilisk_dist_stem)
_basilisk_dist_suffix(_basilisk_dist_suffix_nopgo FALSE)
_basilisk_dist_suffix(_basilisk_dist_suffix_pgo TRUE)
# A universal binary's tier is not an asset and does not publish.
set(_basilisk_pgo_dist_dir "${_basilisk_dist_dir}")
if(BASILISK_UNIVERSAL_TIER)
    set(_basilisk_pgo_dist_dir "")
endif()
set(_basilisk_dist_copy
    "${CMAKE_COMMAND}" -DSRC_DIR=${CMAKE_SOURCE_DIR} -DHEADER=${_basilisk_version_header}
    -DDIST_DIR=${_basilisk_dist_dir} -DSTEM=${_basilisk_dist_stem} -DEXT=${CMAKE_EXECUTABLE_SUFFIX})

# Every build copies its binary into build/dist under a name that says what
# it is (_basilisk_dist_suffix, cmake/dist-copy.cmake). Until the name carried
# the build type, a Debug build in a second directory silently replaced
# basilisk-v1.9.0-windows-x86_64-pext.exe with a 10 MB ASan binary (2026-07-20
# audit); now it lands beside it as ...-pext-debug.exe. A pgo build's child
# builds and a universal binary's tier builds do not publish: the pgo target
# copies its final binary itself, and a tier is not an asset; in a universal
# configure only the universal target publishes, not its baseline engine.
set(_basilisk_may_publish_dist FALSE)
if(_basilisk_pgo STREQUAL "OFF" AND NOT BASILISK_UNIVERSAL_TIER AND NOT BASILISK_UNIVERSAL)
    set(_basilisk_may_publish_dist TRUE)
endif()

if(_basilisk_may_publish_dist)
    add_custom_command(TARGET basilisk POST_BUILD
        COMMAND ${_basilisk_dist_copy} -DBINARY=$<TARGET_FILE:basilisk> -DSUFFIX=${_basilisk_dist_suffix_nopgo}
                -P "${CMAKE_SOURCE_DIR}/cmake/dist-copy.cmake"
        VERBATIM
    )
    # The engine alone without the profile step: the quick build, named -nopgo.
    add_custom_target(nopgo DEPENDS basilisk)
endif()

if(PORTABLE_BUILD)
    set(_basilisk_pgo_portable ON)
else()
    set(_basilisk_pgo_portable OFF)
endif()
# The child builds are named after this build directory and configured from
# the preset of the same name when there is one, else from release; this
# build's instruction-set options are passed to them explicitly.
get_filename_component(_basilisk_pgo_name "${CMAKE_BINARY_DIR}" NAME)
file(READ "${CMAKE_CURRENT_SOURCE_DIR}/CMakePresets.json" _basilisk_presets_json)
if(_basilisk_presets_json MATCHES "\"name\": \"${_basilisk_pgo_name}\"")
    set(_basilisk_pgo_preset_default "${_basilisk_pgo_name}")
else()
    set(_basilisk_pgo_preset_default "release")
endif()
set(BASILISK_PGO_PRESET "${_basilisk_pgo_preset_default}" CACHE STRING "Preset the pgo target's child builds are configured from")

# Clang instrumentation profiles are tied to their LLVM toolchain. Asking the
# selected compiler for its companion tool avoids accidentally merging a
# Homebrew/packaged profile with Apple LLVM or another version found first on
# PATH.
set(_basilisk_llvm_profdata "")
if(CMAKE_CXX_COMPILER_ID MATCHES "Clang")
    execute_process(
        COMMAND "${CMAKE_CXX_COMPILER}" --print-prog-name=llvm-profdata
        RESULT_VARIABLE _basilisk_profdata_result
        OUTPUT_VARIABLE _basilisk_profdata_reported
        ERROR_QUIET
        OUTPUT_STRIP_TRAILING_WHITESPACE
    )

    # GCC-style --print-prog-name output does not necessarily carry the host
    # executable suffix. In particular, MSYS2 Clang reports an absolute
    # C:/.../llvm-profdata path while the file is llvm-profdata.exe. Keep the
    # compiler-selected path (and therefore its LLVM version), but resolve the
    # platform suffix before validating it.
    set(_basilisk_profdata_candidates "${_basilisk_profdata_reported}")
    if(CMAKE_EXECUTABLE_SUFFIX AND
       NOT _basilisk_profdata_reported MATCHES "${CMAKE_EXECUTABLE_SUFFIX}$")
        list(APPEND _basilisk_profdata_candidates
            "${_basilisk_profdata_reported}${CMAKE_EXECUTABLE_SUFFIX}")
    endif()

    if(_basilisk_profdata_result EQUAL 0)
        foreach(_basilisk_profdata_candidate IN LISTS _basilisk_profdata_candidates)
            if(IS_ABSOLUTE "${_basilisk_profdata_candidate}" AND
               EXISTS "${_basilisk_profdata_candidate}")
                execute_process(
                    COMMAND "${_basilisk_profdata_candidate}" --version
                    RESULT_VARIABLE _basilisk_profdata_version_result
                    OUTPUT_QUIET
                    ERROR_QUIET
                )
                if(_basilisk_profdata_version_result EQUAL 0)
                    set(_basilisk_llvm_profdata "${_basilisk_profdata_candidate}")
                    break()
                endif()
            endif()
        endforeach()
    endif()

    if(NOT _basilisk_llvm_profdata)
        message(STATUS
            "The selected Clang compiler has no usable companion llvm-profdata; "
            "driver reported '${_basilisk_profdata_reported}'. Ordinary builds "
            "remain available, but the pgo target will fail"
        )
    else()
        message(STATUS "Basilisk llvm-profdata: ${_basilisk_llvm_profdata}")
    endif()
endif()

# Declared here so the pgo target below forwards it to its child builds; it
# is applied with the other link options further down.
option(STATIC_RUNTIME "Link the C++ runtime and standard library statically" ${MINGW})

add_custom_target(pgo
    COMMAND "${CMAKE_COMMAND}"
        -DPGO_SOURCE_DIR=${CMAKE_SOURCE_DIR}
        -DPGO_PRESET=${BASILISK_PGO_PRESET}
        -DPGO_USE_PEXT=${USE_PEXT}
        -DPGO_USE_AVX2=${USE_AVX2}
        -DPGO_USE_SSE41_POPCNT=${USE_SSE41_POPCNT}
        -DPGO_NAME=${_basilisk_pgo_name}
        -DPGO_UNIVERSAL_TIER=${BASILISK_UNIVERSAL_TIER}
        -DPGO_ALIGN_FUNCTIONS=${BASILISK_ALIGN_FUNCTIONS}
        -DPGO_COMP=${COMP}
        -DPGO_COMPILER_ID=${CMAKE_CXX_COMPILER_ID}
        -DPGO_TUNE=${TUNE}
        -DPGO_DIAGNOSTIC=${DIAGNOSTIC}
        -DPGO_ABLATION=${ABLATION}
        -DPGO_PROFILE_SYMBOLS=${PROFILE_SYMBOLS}
        -DPGO_FULL_LTO=${FULL_LTO}
        -DPGO_IR_PGO=${IR_PGO}
        -DPGO_DEV_ID=${BASILISK_DEV_ID}
        -DPGO_PORTABLE_BUILD=${_basilisk_pgo_portable}
        -DPGO_STATIC_RUNTIME=${STATIC_RUNTIME}
        -DPGO_ARM_OPTION=${BASILISK_PGO_ARM_OPTION}
        -DPGO_ARM_STATE=${BASILISK_PGO_ARM_STATE}
        -DPGO_EVAL_RELATIONAL=${EVAL_RELATIONAL}
        -DPGO_EXECUTABLE_SUFFIX=${CMAKE_EXECUTABLE_SUFFIX}
        -DPGO_DIST_DIR=${_basilisk_pgo_dist_dir}
        -DPGO_DIST_HEADER=${_basilisk_version_header}
        -DPGO_DIST_STEM=${_basilisk_dist_stem}
        -DPGO_DIST_SUFFIX=${_basilisk_dist_suffix_pgo}
        -DPGO_LLVM_PROFDATA=${_basilisk_llvm_profdata}
        -P "${CMAKE_SOURCE_DIR}/cmake/pgo-build.cmake"
    COMMENT "Build Basilisk with profile-guided optimization"
    USES_TERMINAL
    VERBATIM
)
add_dependencies(pgo basilisk_git_version)

# ---------------------------------------------------------------------------
# Optional BMI2 PEXT support (faster sliding piece attacks on Haswell+)
# ---------------------------------------------------------------------------

if(BASILISK_PGO_ARM_OPTION)
    if(NOT BASILISK_PGO_ARM_OPTION MATCHES "^[A-Za-z_][A-Za-z0-9_]*$")
        message(FATAL_ERROR "BASILISK_PGO_ARM_OPTION must be a CMake identifier")
    endif()
    get_property(_basilisk_arm_type CACHE "${BASILISK_PGO_ARM_OPTION}" PROPERTY TYPE)
    if(NOT _basilisk_arm_type STREQUAL "BOOL")
        message(FATAL_ERROR
            "Umbrella arm '${BASILISK_PGO_ARM_OPTION}' is not a declared BOOL option")
    endif()
    if(NOT BASILISK_PGO_ARM_STATE MATCHES "^(ON|OFF)$")
        message(FATAL_ERROR "BASILISK_PGO_ARM_STATE must be ON or OFF")
    endif()
endif()

# 8.6.2a: 64-bit x86 only. The `i.86` (32-bit) alternative was dropped with the
# rest of the 32-bit vestiges — Basilisk is 64-bit-only by contract (see the
# static_assert in src/types.h), and no 32-bit asset has ever been shipped.
if((USE_PEXT OR USE_AVX2 OR USE_SSE41_POPCNT) AND NOT CMAKE_SYSTEM_PROCESSOR MATCHES "x86_64|AMD64|amd64")
    message(FATAL_ERROR "x86 CPU feature builds require a 64-bit x86-64 target")
endif()

if(USE_PEXT)
    foreach(_tgt IN LISTS _ALL_TARGETS)
        target_compile_definitions(${_tgt} PRIVATE USE_PEXT)
    endforeach()
    foreach(_tgt IN LISTS _ISA_TARGETS)
        if(NOT _tgt STREQUAL "basilisk_launcher")
            target_compile_options(${_tgt} PRIVATE
                -mavx2 -msse4.1 -mpopcnt -mbmi -mbmi2 -mlzcnt)
        endif()
    endforeach()
endif()

if(USE_AVX2)
    foreach(_tgt IN LISTS _ALL_TARGETS)
        target_compile_definitions(${_tgt} PRIVATE USE_AVX2)
    endforeach()
    foreach(_tgt IN LISTS _ISA_TARGETS)
        if(NOT _tgt STREQUAL "basilisk_launcher")
            target_compile_options(${_tgt} PRIVATE -mavx2 -msse4.1 -mpopcnt)
        endif()
    endforeach()
endif()

if(USE_SSE41_POPCNT)
    foreach(_tgt IN LISTS _ALL_TARGETS)
        target_compile_definitions(${_tgt} PRIVATE USE_SSE41_POPCNT)
    endforeach()
    foreach(_tgt IN LISTS _ISA_TARGETS)
        if(NOT _tgt STREQUAL "basilisk_launcher")
            target_compile_options(${_tgt} PRIVATE -msse4.1 -mpopcnt)
        endif()
    endforeach()
endif()

# The launcher performs the runtime feature check before entering specialized
# engine code. Keep it out of LTO so the linker cannot inline that code ahead
# of the guard or fold the check using the tier's static feature assumptions.
set_target_properties(basilisk_launcher PROPERTIES
    INTERPROCEDURAL_OPTIMIZATION FALSE
    INTERPROCEDURAL_OPTIMIZATION_RELEASE FALSE
    INTERPROCEDURAL_OPTIMIZATION_RELWITHDEBINFO FALSE
)

# ---------------------------------------------------------------------------
# Universal x86-64 binary (analysis/universal_binary_2026-10.md)
# ---------------------------------------------------------------------------
# A tier is an ordinary PGO build of one ISA level whose engine link also keeps
# what LTO produced, as assembly: GCC's -save-temps keeps each partition's
# (basilisk.ltrans<N>.ltrans.s), and Clang links the same objects a second time
# with the linker writing assembly instead of an executable. Stockfish's route,
# for both compilers. cmake/universal-tiers.cmake builds the four tiers, renames
# every symbol each defines under its tier's name in that text and assembles
# it; the dispatcher, built here for the baseline, links them with one baseline
# Fathom and the runtime. Nothing but the dispatcher runs before a tier is
# chosen, so no tier object may carry an initialiser (the script checks).
if(BASILISK_UNIVERSAL_TIER OR BASILISK_UNIVERSAL)
    if(NOT CMAKE_CXX_COMPILER_ID MATCHES "Clang|GNU" OR APPLE
       OR NOT CMAKE_SYSTEM_PROCESSOR MATCHES "x86_64|AMD64|amd64")
        message(FATAL_ERROR "The universal binary is built with Clang or GCC for x86-64 Windows or Linux")
    endif()
    if(NOT PORTABLE_BUILD)
        message(FATAL_ERROR "The universal binary's builds need PORTABLE_BUILD=ON: "
                            "-march=native and a tier chosen at run time contradict each other")
    endif()
    foreach(_flavor TUNE DIAGNOSTIC ABLATION TEXEL)
        if(${_flavor})
            message(FATAL_ERROR "The universal binary is a Release build; "
                                "the ${_flavor} flavor stays single-tier")
        endif()
    endforeach()
    if(BASILISK_UNIVERSAL_TIER AND BASILISK_UNIVERSAL)
        message(FATAL_ERROR "BASILISK_UNIVERSAL_TIER builds one tier; BASILISK_UNIVERSAL links them")
    endif()
endif()

if(BASILISK_UNIVERSAL_TIER)
    if(USE_PEXT)
        set(_basilisk_tier pext)
    elseif(USE_AVX2)
        set(_basilisk_tier avx2)
    elseif(USE_SSE41_POPCNT)
        set(_basilisk_tier sse41-popcnt)
    else()
        set(_basilisk_tier base)
    endif()
    target_compile_definitions(basilisk PRIVATE BASILISK_UNIVERSAL_TIER="${_basilisk_tier}")
    target_compile_definitions(basilisk_launcher PRIVATE BASILISK_UNIVERSAL_TIER="${_basilisk_tier}")
    # The instrumented build links without LTO, so it has nothing to keep.
    if(NOT _basilisk_pgo STREQUAL "GENERATE")
        if(CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
            target_link_options(basilisk PRIVATE $<$<CONFIG:Release>:-save-temps=obj>)
        else()
            # basilisk_tier_asm, defined at the end of this file once every
            # option of basilisk's link is known, is that link again.
            set(_basilisk_tier_asm TRUE)
        endif()
    endif()
endif()

if(BASILISK_UNIVERSAL)
    if(USE_PEXT OR USE_AVX2 OR USE_SSE41_POPCNT)
        message(FATAL_ERROR "BASILISK_UNIVERSAL is configured for the baseline: "
                            "the dispatcher and Fathom run on every CPU")
    endif()
    if(NOT _basilisk_pgo STREQUAL "OFF")
        message(FATAL_ERROR "BASILISK_UNIVERSAL links PGO tiers and is configured with BASILISK_PGO=OFF")
    endif()
    # Without it the relink moves the hot functions off their cache-line
    # placement in the tier build, which read 0.58% slower (BAS-P20, BAS-P21).
    if(NOT BASILISK_ALIGN_FUNCTIONS STREQUAL "64")
        message(FATAL_ERROR "BASILISK_UNIVERSAL needs BASILISK_ALIGN_FUNCTIONS=64, as the universal preset sets")
    endif()
    find_package(Python3 3.8 REQUIRED COMPONENTS Interpreter)
    set(_basilisk_tiers_dir "${CMAKE_BINARY_DIR}/tiers")
    set(_basilisk_tier_objects "${_basilisk_tiers_dir}/objects.rsp")
    add_custom_target(universal_tiers
        COMMAND "${CMAKE_COMMAND}"
            -DUT_SOURCE_DIR=${CMAKE_SOURCE_DIR}
            -DUT_NAME=${_basilisk_pgo_name}
            -DUT_TIERS_DIR=${_basilisk_tiers_dir}
            -DUT_PYTHON=${Python3_EXECUTABLE}
            -DUT_COMPILER_ID=${CMAKE_CXX_COMPILER_ID}
            -DUT_COMP=${COMP}
            -DUT_STATIC_RUNTIME=${STATIC_RUNTIME}
            -DUT_DEV_ID=${BASILISK_DEV_ID}
            -DUT_ALIGN_FUNCTIONS=${BASILISK_ALIGN_FUNCTIONS}
            -DUT_NM=${CMAKE_NM}
            -DUT_OBJDUMP=${CMAKE_OBJDUMP}
            -DUT_CXX_COMPILER=${CMAKE_CXX_COMPILER}
            -DUT_CXX_COMPILER_VERSION=${CMAKE_CXX_COMPILER_VERSION}
            -P "${CMAKE_SOURCE_DIR}/cmake/universal-tiers.cmake"
        BYPRODUCTS "${_basilisk_tier_objects}"
        COMMENT "Building the universal binary's four PGO tiers"
        USES_TERMINAL
        VERBATIM
    )
    add_executable(basilisk_universal EXCLUDE_FROM_ALL src/main.cpp)
    add_dependencies(basilisk_universal universal_tiers)
    target_include_directories(basilisk_universal PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/src)
    target_compile_definitions(basilisk_universal PRIVATE BASILISK_UNIVERSAL)
    target_compile_options(basilisk_universal PRIVATE
        -Wall -Wextra -Wpedantic -Wshadow -Wconversion -Wno-unused-parameter
        $<$<BOOL:${WARNINGS_AS_ERRORS}>:-Werror> -O2)
    # The tiers' objects first, then the baseline Fathom they call, then the
    # runtime: every tier symbol and section is renamed, so link order decides
    # nothing.
    target_link_options(basilisk_universal PRIVATE "@${_basilisk_tier_objects}")
    target_link_libraries(basilisk_universal PRIVATE fathom)
    if(STATIC_RUNTIME)
        target_link_options(basilisk_universal PRIVATE -static)
    endif()
    set_target_properties(basilisk_universal PROPERTIES
        OUTPUT_NAME basilisk-universal
        LINK_DEPENDS "${_basilisk_tier_objects}")
    add_custom_target(universal
        COMMAND ${_basilisk_dist_copy} -DBINARY=$<TARGET_FILE:basilisk_universal> -DSUFFIX=
                -P "${CMAKE_SOURCE_DIR}/cmake/dist-copy.cmake"
        VERBATIM
    )
    add_dependencies(universal basilisk_universal basilisk_git_version)
endif()

# ---------------------------------------------------------------------------
# Static runtime (default ON on MinGW to avoid libc++.dll / libgcc_s.dll
# dependency failures when the binary is run outside the MSYS2 environment)
# ---------------------------------------------------------------------------
if(STATIC_RUNTIME)
    if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
        foreach(_tgt IN LISTS _ALL_TARGETS)
            target_link_options(${_tgt} PRIVATE -static)
        endforeach()
        message(STATUS "Static runtime linking enabled (-static)")
    endif()
endif()

# ---------------------------------------------------------------------------
# Default build type
# ---------------------------------------------------------------------------
if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
    message(STATUS "Build type not set — defaulting to Release")
    set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)
    set_property(CACHE CMAKE_BUILD_TYPE PROPERTY STRINGS Debug Release RelWithDebInfo MinSizeRel)
endif()

# ---------------------------------------------------------------------------
# A universal tier's assembly (Clang)
# ---------------------------------------------------------------------------
# The engine's link again, over the same objects and libraries with every one
# of its options, but the linker writes the LTO output as assembly instead of
# linking an executable (cmake/universal-tiers.cmake collects it). The
# launcher's main stays in the link, so LTO keeps what the executable keeps.
if(_basilisk_tier_asm)
    add_executable(basilisk_tier_asm EXCLUDE_FROM_ALL
        $<TARGET_OBJECTS:basilisk_launcher> $<TARGET_OBJECTS:basilisk>)
    get_target_property(_basilisk_link_libraries basilisk LINK_LIBRARIES)
    get_target_property(_basilisk_link_options basilisk LINK_OPTIONS)
    if(NOT _basilisk_link_options)
        set(_basilisk_link_options "")
    endif()
    if(WIN32)
        list(APPEND _basilisk_link_options "-Wl,--lto-emit-asm")
    else()
        list(APPEND _basilisk_link_options "-Wl,-plugin-opt=emit-asm")
    endif()
    set_target_properties(basilisk_tier_asm PROPERTIES
        LINK_LIBRARIES "${_basilisk_link_libraries}"
        LINK_OPTIONS "${_basilisk_link_options}"
        INTERPROCEDURAL_OPTIMIZATION_RELEASE TRUE
        LINKER_LANGUAGE CXX)
endif()
