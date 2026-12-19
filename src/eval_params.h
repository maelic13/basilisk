#pragma once

#include <cstdint>
#include <span>
#include <type_traits>

// The evaluation's fitted weights. init_eval_tables(p) must run again whenever
// p changes: it bakes material and piece-square values into the run-time
// tables.
// EVAL_PARAM_LIST(X) expands X(display_name, member, length). An array member
// is int[length]; a scalar is int, read as (&p.member)[0].

#include "eval_rb_params.h"

// ---- Helpers for iterating EVAL_PARAM_LIST generically --------------------
// Returns int* to the first element of a parameter field, whether it is a
// plain scalar (int) or a fixed-size array (int[N] / int[R][C] sub-row).
// Usage in a macro expansion: eval_param_ptr(p.member) or eval_param_cptr(p.member).
template<typename T>
inline int* eval_param_ptr(T& v) {
    if constexpr (std::is_array_v<T>) return v;
    else return &v;
}
template<typename T>
inline const int* eval_param_cptr(const T& v) {
    if constexpr (std::is_array_v<T>) return v;
    else return &v;
}

// Span forms: the length travels with the pointer, so a caller cannot pass the
// wrong one.
template<typename T>
inline std::span<int> eval_param_span(T& v, size_t len) {
    return std::span<int>(eval_param_ptr(v), len);
}
template<typename T>
inline std::span<const int> eval_param_cspan(const T& v, size_t len) {
    return std::span<const int>(eval_param_cptr(v), len);
}

// ---- X-macro parameter registry -------------------------------------------
// Usage: EVAL_PARAM_LIST(X) expands X(display_name, member, length).
//   Arrays (length > 1): p.member[i] for i in [0, length).
//   Scalars (length == 1): (&p.member)[0] gives the single int.
//   PST sub-rows (e.g. pst_mg[0]): int[64] decaying to int*, p.pst_mg[0][i].

// ---- Texel trace infrastructure (TEXEL_TRACE builds only) -----------------
// These definitions depend on EVAL_PARAM_LIST and therefore live after it.
#ifdef TEXEL_TRACE

// Group enum: one enumerator per EVAL_PARAM_LIST entry, in order.
enum EvalParamGroup : int {
#define X(name, member, len) EPG_##name,
    EVAL_PARAM_LIST(X)
#undef X
    EPG_COUNT
};

// Per-group lengths (same order as EVAL_PARAM_LIST).
constexpr int EVAL_PARAM_LENS[] = {
#define X(name, member, len) (len),
    EVAL_PARAM_LIST(X)
#undef X
};

// Flat offset: number of scalar elements before group g.
constexpr int eval_param_offset(int g) {
    int off = 0;
    for (int i = 0; i < g; i++) off += EVAL_PARAM_LENS[i];
    return off;
}

// Total flat element count across all groups.
constexpr int EVAL_PARAM_FLAT_SIZE = eval_param_offset(EPG_COUNT);

// One position's trace: mg[i] and eg[i] are how often parameter i counts in
// each half, positive for White, and phase is 0 to 24. What else the score
// holds is in g_rest (EvalRestTrace below).
struct EvalTrace {
    int16_t mg[EVAL_PARAM_FLAT_SIZE];
    int16_t eg[EVAL_PARAM_FLAT_SIZE];
    int phase;
};

// Thread-local trace populated by every evaluate() call in TEXEL_TRACE builds.
// Caller must zero this before calling evaluate().
extern thread_local EvalTrace g_trace;

// Reconstruct the linear part of the eval from trace counts and weights.
// Returns (mg_dot * phase + eg_dot * (24 - phase)) / 24.
int reconstruct(const EvalTrace& tr, const EvalParams& w);

// What the score holds beyond the traced terms, by source: the untraced
// additions, the sum the final taper read, that taper, and what the endgame
// step returned. White's view; the caller zeroes it with g_trace.
enum EvalRestSource : int {
    REST_IMBALANCE,    // (White's polynomial - Black's) / 16, both halves
    REST_KING_DANGER,  // the danger index's square over 4096 and sixteenth
    REST_SPACE,        // the space count times the weight squared, over 256
    REST_SOURCE_NB
};
// What apply_endgame did to the tapered score it was given: left it, scaled it
// by num / den (C++ integer division), or replaced it outright with a known
// result. `verdict` is its draw verdict.
enum EvalEndgameKind : int { EG_UNCHANGED, EG_SCALED, EG_OVERRIDE };
struct EvalEndgameStep {
    int kind;
    int num, den;
    bool verdict;
};
// How the evaluation served its value: in the families' units until `t`, then
// centipawns, White's view except `served`. The traced build evaluates past
// both lazy exits, so the lazy fields hold what a release build would have
// served from.
struct EvalRestTrace {
    int mg[REST_SOURCE_NB];
    int eg[REST_SOURCE_NB];
    int lazy_mg[REST_SOURCE_NB];
    int lazy_eg[REST_SOURCE_NB];
    int lazy;
    int sum_mg, sum_eg;    // the sum served from, before winnable
    int complexity;        // winnable's complexity, which no slot moves
    int ph;                // the phase, 0 to 128
    int general_sf;        // the general heuristics' factor
    int t;                 // the converted taper at a factor of 64
    int drive;             // the mate drive's tapered addition to t
    int white;             // after the endgame layer
    EvalEndgameStep step;  // the layer on t + drive
    int served;            // side to move, before the rule-50 damping
};
extern thread_local EvalRestTrace g_rest;
extern thread_local EvalTrace g_lazy_trace;
// apply_endgame's last step, set by every call.
extern thread_local EvalEndgameStep g_endgame_step;

#endif // TEXEL_TRACE
