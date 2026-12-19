#pragma once

// Search parameters, one X(field, UciName, default, min, max) line each. A
// line generates the struct field, the Tune build's UCI option and its clamp,
// so they cannot drift apart. Outside a Tune build the kernel's lines fold to
// compile-time constants.
// BASILISK_ROOT_PARAMS is the driver's table, BASILISK_CLOCK_PARAMS the
// clock's, the rest the node kernel's. Tune surfaces are generated from these
// lines by tools/generate_spsa_surface.py.

// ---- The driver: aspiration window and time management ----------------------
//
// tm_opt_mult and tm_max_mult scale every move's optimum and maximum, in
// percent; the rest of the clock's parameters follow in their own table.
#define BASILISK_ROOT_PARAMS(X)                                          \
    /* Aspiration window */                                              \
    X(aspiration_delta,      AspirationDelta,       19,   10,    60)     \
    /* Time management */                                                \
    X(tm_opt_mult,           TmOptMult,            113,   50,   200)     \
    X(tm_max_mult,           TmMaxMult,            100,   50,   200)

// The clock (src/root_clock.h). Falling score: the weights of the last move's
// average and of the score four iterations ago, the factor's start in
// hundredths of a percent and its ceiling in thousandths. Settled move: the
// iterations, in hundredths, between which it goes from spending to saving.
// tm_changes is hundredths a best-move change, tm_behind the percent of the
// clocks' relative difference cut when behind (past 100 it could cut the whole
// optimum), tm_deepen the percent of the move's time past which the next
// iteration is not deepened.
#define BASILISK_CLOCK_PARAMS(X)                                         \
    X(tm_fall_average,       TmFallAverage,        308,    0,  1500)     \
    X(tm_fall_score,         TmFallScore,          144,    0,   800)     \
    X(tm_fall_base,          TmFallBase,          2165, -4000,  5000)     \
    X(tm_fall_most,          TmFallMost,          1726, 1000,  3000)     \
    X(tm_settle_from,        TmSettleFrom,         496,    0,   800)     \
    X(tm_settle_to,          TmSettleTo,          1884,  900,  2900)     \
    X(tm_changes,            TmChanges,            204,   50,   500)     \
    X(tm_behind,             TmBehind,              91,    0,   100)     \
    X(tm_deepen,             TmDeepen,              49,   20,   100)

// The node kernel. Units are evaluation units unless a line says otherwise.
// - Razoring: to quiescence below alpha - margin * depth.
// - Reverse futility: returns (w * beta + (1024 - w) * eval) / 1024 when the
//   estimate clears beta by per_ply * depth - improving - worsening +
//   correction * corr_mult / 1024.
// - Late move pruning: quiets stop after (base + d^2 * square_scale / 16) / (2
//   - improving) moves.
// - Capture futility: base + slope * lmrDepth + captured value + history /
//   div; capture SEE below -(coeff * depth + history / div).
// - Quiets: continuation history below -slope * depth, futility base + slope *
//   lmrDepth, SEE below -coeff * lmrDepth^2.
// - Late move reductions: R[d] * R[moves] with R[i] = table_scale / 128 *
//   ln(i), then terms in 1024ths of a ply.
// - History: bonus min(slope * depth - 81, cap), malus min(slope * depth -
//   235, cap), each earlier quiet decay / 1024 less than the next.
// - Correction: clamp(error * depth * scale / 128, +/-256) in 128ths.
// F lines are read and advertised but never tuned: their response is a
// staircase.
#define BASILISK_CORE_KERNEL_PARAMS(X, F)                                \
    /* Node margins */                                                   \
    X(razor_margin,          CoreRazorMargin,       259,  128,   527)    \
    X(rfp_per_ply,           CoreRfpPerPly,          89,   40,   227)    \
    X(rfp_improving,         CoreRfpImproving,       89,   35,   160)    \
    X(rfp_worsening,         CoreRfpWorsening,       13,    0,    60)    \
    X(rfp_corr_mult,         CoreRfpCorrMult,       407,    0,  2048)    \
    X(rfp_depth_cap,         CoreRfpDepthCap,          7,    3,    19)    \
    X(rfp_beta_weight,       CoreRfpBetaWeight,     638,  512,  1024)    \
    /* Move-loop pruning */                                              \
    X(lmp_base,              CoreLmpBase,             3,    0,     8)    \
    X(lmp_square_scale,      CoreLmpSquareScale,     16,    8,    32)    \
    X(quiet_fut_base,        CoreQuietFutBase,      176,   80,   300)    \
    X(quiet_fut_slope,       CoreQuietFutSlope,     106,   34,   190)    \
    X(quiet_fut_alpha_term,  CoreQuietFutAlphaTerm,  27,    0,    90)    \
    X(quiet_fut_depth_cap,   CoreQuietFutDepthCap,   10,    4,    12)    \
    X(capt_fut_base,         CoreCaptFutBase,        73,   40,   270)    \
    X(capt_fut_slope,        CoreCaptFutSlope,       95,   30,   390)    \
    X(capt_fut_hist_div,     CoreCaptFutHistDiv,     17,    8,   128)    \
    X(capt_fut_depth_cap,    CoreCaptFutDepthCap,     3,    2,    10)    \
    X(cont_hist_prune_slope, CoreContHistPruneSlope, 3386, 1500, 8000)   \
    F(quiet_see_coeff,       CoreQuietSeeCoeff,      10,    4,    30)    \
    X(capt_see_coeff,        CoreCaptSeeCoeff,       60,   30,   200)    \
    X(capt_see_hist_div,     CoreCaptSeeHistDiv,     72,   20,   200)    \
    /* Late-move reductions (1024ths of a ply) and re-search */          \
    X(lmr_table_scale,       CoreLmrTableScale,    3260, 1500,  4500)    \
    X(lmr_offset,            CoreLmrOffset,          909,    0,  2000)    \
    X(lmr_not_improving,     CoreLmrNotImproving,   221,    0,   500)    \
    X(lmr_tt_pv,             CoreLmrTtPv,           950,    0,  2000)    \
    X(lmr_tt_pv_base,        CoreLmrTtPvBase,      3035,    0,  6000)    \
    X(lmr_tt_pv_pv_node,     CoreLmrTtPvPvNode,    1014,    0,  2500)    \
    X(lmr_tt_pv_above_alpha, CoreLmrTtPvAboveAlpha, 736,    0,  2000)    \
    X(lmr_tt_pv_depth_ok,    CoreLmrTtPvDepthOk,    886,    0,  2000)    \
    X(lmr_cut_node,          CoreLmrCutNode,       3412, 1500,  7000)    \
    X(lmr_cut_node_no_tt,    CoreLmrCutNodeNoTt,    821,    0,  2500)    \
    X(lmr_tt_capture,        CoreLmrTtCapture,     1005,    0,  2500)    \
    X(lmr_cutoff_cnt,        CoreLmrCutoffCnt,      324,    0,  1000)    \
    X(lmr_cutoff_cnt2,       CoreLmrCutoffCnt2,    1058,    0,  2500)    \
    X(lmr_cutoff_cnt_all,    CoreLmrCutoffCntAll,   909,    0,  2500)    \
    X(lmr_stat_scale,        CoreLmrStatScale,      579,  100,  1200)    \
    X(lmr_alpha_eval_scale,  CoreLmrAlphaEvalScale,   2,    1,    10)    \
    X(lmr_all_node_scale,    CoreLmrAllNodeScale,   246,    0,   800)    \
    X(research_deeper,       CoreResearchDeeper,     13,    4,    40)    \
    /* History update policy */                                          \
    X(quiet_bonus_cap,       CoreQuietBonusCap,    1501,  600,  3000)    \
    X(quiet_bonus_slope,     CoreQuietBonusSlope,   147,   60,   300)    \
    X(malus_cap,             CoreMalusCap,         2262,  900,  4500)    \
    X(malus_slope,           CoreMalusSlope,        939,  400,  2000)    \
    X(malus_decay,           CoreMalusDecay,        947,  700,  1024)    \
    X(main_hist_decay,       CoreMainHistDecay,     779,  400,  1024)    \
    /* TT cutoff training */                                             \
    X(tt_cutoff_bonus_slope, CoreTtCutoffBonusSlope, 144,    0,   300)   \
    /* Correction */                                                     \
    X(corr_update_scale,     CoreCorrUpdateScale,    24,    4,    64)     \
    X(corr_cont_weight,      CoreCorrContWeight,  10424, 2000, 16000)

// Small-range lines S(field, UciName, default, min, max): advertised in Tune
// builds, never on a tune's surface. razor_depth_cap is the deepest node
// razoring runs at.
#define BASILISK_CORE_KERNEL_SWITCHES(S)                                 \
    S(razor_depth_cap,       CoreRazorDepthCap,      1,    1,     3)

// Null move, ProbCut, singular extensions and the proof searches. X lines are
// tunable, F lines fixed terms, S lines small ranges.
// - Null move: at a cut node, when the static eval is at least beta - per_ply
//   * depth - improving + base; R = red_base + depth / red_depth_div +
//   max((static eval - beta) / red_eval_div, 0). Verified from verify_depth.
// - ProbCut: beta' = beta + base - improving; the capture's SEE must clear
//   beta' - static eval, and the value returned is less the margin.
// - Singular: the bound is the TT score less (margin + margin_ttpv) * depth /
//   63. The double and triple bars are base + pv + quiet + deep, less
//   min(|correction| / corr_div, corr_cap).
// - Multi-cut: trains the TT-move history by -(mc_tmh_base + mc_tmh_slope *
//   depth).
// - No singular search at root depth >= seek_mate_depth with a root score of
//   at least seek_mate_score either way.
#define BASILISK_B3_PARAMS(X, F, S)                                   \
    /* Null move */                                                    \
    X(b3_nmp_per_ply,        B3NmpPerPly,           10,    2,    32)     \
    X(b3_nmp_improving,      B3NmpImproving,        15,    0,    40)     \
    X(b3_nmp_base,           B3NmpBase,            182,   50,   300)     \
    X(b3_nmp_red_base,       B3NmpRedBase,           4,    1,    10)     \
    X(b3_nmp_red_eval_div,   B3NmpRedEvalDiv,       81,   36,   256)     \
    F(b3_nmp_red_depth_div,  B3NmpRedDepthDiv,       3,    2,     6)     \
    F(b3_nmp_beta_floor,     B3NmpBetaFloor,      -501, -2000,    0)     \
    F(b3_nmp_verify_depth,   B3NmpVerifyDepth,      16,    8,    32)     \
    /* Internal iterative reduction */                                   \
    X(b3_iir_min_depth,      B3IirMinDepth,          7,    3,    14)     \
    /* ProbCut */                                                        \
    X(b3_probcut_base,       B3ProbCutBase,         64,   34,   240)     \
    X(b3_probcut_improving,  B3ProbCutImproving,    17,    0,    48)     \
    F(b3_probcut_min_depth,  B3ProbCutMinDepth,      3,    2,     8)     \
    F(b3_probcut_depth,      B3ProbCutDepth,         3,    2,     6)     \
    F(b3_probcut_depth_improving, B3ProbCutDepthImproving, 5, 3,    8)     \
    /* Singular extension */                                             \
    F(b3_sing_min_depth,     B3SingMinDepth,         6,    4,    10)     \
    X(b3_sing_margin,        B3SingMargin,         125,   13,   378)     \
    X(b3_sing_margin_ttpv,   B3SingMarginTtPv,       9,    0,   126)     \
    X(b3_sing_double_base,   B3SingDoubleBase,      -3,  -40,    40)     \
    X(b3_sing_double_pv,     B3SingDoublePv,        62,    0,   120)     \
    X(b3_sing_double_quiet,  B3SingDoubleQuiet,    -43,  -90,     0)     \
    X(b3_sing_double_deep,   B3SingDoubleDeep,     -11,  -30,     0)     \
    X(b3_sing_triple_base,   B3SingTripleBase,      25,  -20,    60)     \
    X(b3_sing_triple_pv,     B3SingTriplePv,        86,    0,   160)     \
    X(b3_sing_triple_quiet,  B3SingTripleQuiet,      2, -110,    60)     \
    X(b3_sing_triple_ttpv,   B3SingTripleTtPv,      17,    0,    60)     \
    X(b3_sing_triple_deep,   B3SingTripleDeep,      -9,  -30,     0)     \
    F(b3_sing_corr_div,      B3SingCorrDiv,     202423, 50000, 800000)   \
    F(b3_sing_corr_cap,      B3SingCorrCap,         97,    0,   300)     \
    F(b3_sing_tmh_mult,      B3SingTmhMult,        331,    0,  1000)     \
    F(b3_sing_negative,      B3SingNegative,         3,    0,     4)     \
    F(b3_sing_mc_tmh_base,   B3SingMcTmhBase,      409,    0,  1000)     \
    F(b3_sing_mc_tmh_slope,  B3SingMcTmhSlope,     111,    0,   300)     \
    F(b3_sing_mc_corr,       B3SingMcCorr,         177,    0,   400)     \
    F(b3_seek_mate_depth,    B3SeekMateDepth,       12,    8,    64)     \
    F(b3_seek_mate_score,    B3SeekMateScore,      564,  100,  2000)

// Quiescence. b4_qs_fut_base is added to the corrected static eval for
// futility. The blends are the value's weight in 1024ths, the rest going to
// beta, at a stand-pat cut and at any other fail high. b4_qs_move_count prunes
// captures after this many unless a check, promotion or recapture (64 turns it
// off); b4_qs_see_margin is the SEE every capture must clear.
#define BASILISK_B4_PARAMS(X, F, S)                                      \
    X(b4_qs_fut_base,        B4QsFutBase,           91,   40,   220)     \
    X(b4_qs_stand_pat_blend, B4QsStandPatBlend,    435,  256,  1024)     \
    X(b4_qs_fail_high_blend, B4QsFailHighBlend,    464,  256,  1024)     \
    F(b4_qs_move_count,      B4QsMoveCount,          2,    1,    64)     \
    F(b4_qs_see_margin,      B4QsSeeMargin,        -28, -200,     0)

// The root's aspiration window, in thousandths of a unit: b5_asp_base +
// (thread % 8) * 282 + |mean square of the line's scores| * 1000 /
// b5_asp_msq_div, around the line's average score, growing by b5_asp_growth /
// 128 a failure.
// b5_fail_high_stop: the percent of the optimum past which a fail high on the
// previous best move ends the search; 0 never.
#define BASILISK_B5_PARAMS(X, F, S)                                      \
    X(b5_asp_base,           B5AspBase,           2391,  500, 40000)     \
    X(b5_asp_msq_div,        B5AspMsqDiv,         3647, 1000, 12000)     \
    X(b5_asp_growth,         B5AspGrowth,           46,   32,    96)     \
    S(b5_fail_high_stop,     B5FailHighStop,       200,    0,   400)

#define BASILISK_KERNEL_PARAMS(X) BASILISK_CORE_KERNEL_PARAMS(X, X)
#define BASILISK_KERNEL_SWITCHES(S) BASILISK_CORE_KERNEL_SWITCHES(S)

#define BASILISK_SEARCH_PARAMS(X) \
    BASILISK_KERNEL_PARAMS(X)     \
    BASILISK_ROOT_PARAMS(X)

// A kernel line that a test assigns stays a run-time field in every build; it
// is named here, one probe each.
#define BASILISK_PARAM_RUNTIME_b3_nmp_verify_depth BASILISK_PARAM_PROBE
#define BASILISK_PARAM_RUNTIME_b4_qs_fut_base BASILISK_PARAM_PROBE
#define BASILISK_PARAM_RUNTIME_b4_qs_fail_high_blend BASILISK_PARAM_PROBE
#define BASILISK_PARAM_RUNTIME_b4_qs_move_count BASILISK_PARAM_PROBE
#define BASILISK_PARAM_RUNTIME_b4_qs_see_margin BASILISK_PARAM_PROBE

#define BASILISK_PARAM_PROBE ~, 1
#define BASILISK_PARAM_SECOND(a, b, ...) b
#define BASILISK_PARAM_IS_PROBE(...) BASILISK_PARAM_SECOND(__VA_ARGS__, 0, ~)
#define BASILISK_PARAM_IS_RUNTIME(field) BASILISK_PARAM_IS_PROBE(BASILISK_PARAM_RUNTIME_##field)
#define BASILISK_PARAM_CAT(a, b) BASILISK_PARAM_CAT_I(a, b)
#define BASILISK_PARAM_CAT_I(a, b) a##b
#define BASILISK_PARAM_DECL_1(field, def) int field = def;
#define BASILISK_PARAM_DECL_0(field, def) static constexpr int field = def;

struct SearchParams {
#define BASILISK_SEARCH_PARAM_FIELD(field, uci, def, lo, hi) int field = def;
#ifdef BASILISK_TUNE
#define BASILISK_KERNEL_PARAM_FIELD(field, uci, def, lo, hi) int field = def;
#else
#define BASILISK_KERNEL_PARAM_FIELD(field, uci, def, lo, hi) \
    BASILISK_PARAM_CAT(BASILISK_PARAM_DECL_, BASILISK_PARAM_IS_RUNTIME(field))(field, def)
#endif
    BASILISK_KERNEL_PARAMS(BASILISK_KERNEL_PARAM_FIELD)
    BASILISK_ROOT_PARAMS(BASILISK_SEARCH_PARAM_FIELD)
    BASILISK_CLOCK_PARAMS(BASILISK_SEARCH_PARAM_FIELD)
    BASILISK_KERNEL_SWITCHES(BASILISK_SEARCH_PARAM_FIELD)
    BASILISK_B3_PARAMS(BASILISK_KERNEL_PARAM_FIELD, BASILISK_KERNEL_PARAM_FIELD,
                       BASILISK_KERNEL_PARAM_FIELD)
    BASILISK_B4_PARAMS(BASILISK_KERNEL_PARAM_FIELD, BASILISK_KERNEL_PARAM_FIELD,
                       BASILISK_KERNEL_PARAM_FIELD)
    BASILISK_B5_PARAMS(BASILISK_SEARCH_PARAM_FIELD, BASILISK_SEARCH_PARAM_FIELD,
                       BASILISK_SEARCH_PARAM_FIELD)
#undef BASILISK_KERNEL_PARAM_FIELD
#undef BASILISK_SEARCH_PARAM_FIELD
};
