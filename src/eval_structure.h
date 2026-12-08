#pragma once

// The rebuilt evaluation's structure coordinates: the magnitudes no Texel
// stage fits, and the king-danger and space knobs it freezes. This table is
// their one source. A release build reads each structure coordinate as a
// compile-time constant at its seed; a Tune build reads it at run time and
// advertises it, with the knobs, as a UCI option `Eval<Name>` with the range
// the tune may move it in. The surface, its ranges and the reasons are
// `analysis/c61_hce_surface_2026-12-04.md` (Amendment 1).
//
// Some coordinates are written in a finer unit than the form they replace,
// so that one tune step resolves; each re-gauge was exact when it was made:
// the complexity weights and the scale-factor bases and weights in eighths,
// the mate drive's weights in eighths, the pawnless scaler's steps in 256ths
// and king danger's endgame scale in 1024ths.
//
// E(field, UciName, value, min, max): the values are C.6's tune's theta
// (BAS-E69), the ranges its registration's.

#define BASILISK_EVAL_STRUCTURE(E)                                                  \
    /* The phase: non-pawn material at or above the first is all middlegame,  */  \
    /* at or below the second all endgame. The ranges are disjoint.            */  \
    E(midgame_limit,         EvalMidgameLimit,          15205,  9000, 16604)        \
    E(endgame_limit,         EvalEndgameLimit,           3645,  1958,  7830)        \
    /* The lazy exits: half the halves' sum against threshold + npm / div.     */  \
    E(lazy_threshold_1,      EvalLazyThreshold1,         1428,   700,  2800)        \
    E(lazy_threshold_2,      EvalLazyThreshold2,         1368,   650,  2600)        \
    E(lazy_npm_div,          EvalLazyNpmDiv,               66,    32,   128)        \
    /* King danger: the index above which it is paid, and its endgame part.   */  \
    E(kd_threshold,          EvalKdThreshold,              98,     0,   200)        \
    E(kd_eg_scale,           EvalKdEgScale,                64,    32,   128)        \
    /* Space: the non-pawn material below which it is not counted.            */  \
    E(space_threshold,       EvalSpaceThreshold,        11678,  6111, 16604)        \
    /* winnable()'s complexity, in eighths; the middlegame offset in units.   */  \
    E(cx_passed,             EvalCxPassed,                 76,    36,   144)        \
    E(cx_pawns,              EvalCxPawns,                  99,    48,   192)        \
    E(cx_outflanking,        EvalCxOutflanking,            73,    36,   144)        \
    E(cx_both_flanks,        EvalCxBothFlanks,            174,    84,   336)        \
    E(cx_infiltration,       EvalCxInfiltration,          198,    96,   384)        \
    E(cx_pawn_ending,        EvalCxPawnEnding,            429,   204,   816)        \
    E(cx_almost_unwinnable,  EvalCxAlmostUnwinnable,      334,   172,   688)        \
    E(cx_offset,             EvalCxOffset,                838,   440,  1760)        \
    E(cx_mg_offset,          EvalCxMgOffset,               52,    25,   100)        \
    /* The general scale factors, of 64, their bases and weights in eighths.  */  \
    E(sf_ocb_alone_base,     EvalSfOcbAloneBase,          139,    72,   288)        \
    E(sf_ocb_alone_passer,   EvalSfOcbAlonePasser,         34,    16,    64)        \
    E(sf_ocb_pieces_base,    EvalSfOcbPiecesBase,         190,    88,   352)        \
    E(sf_ocb_pieces_piece,   EvalSfOcbPiecesPiece,         24,    12,    48)        \
    E(sf_rooks_one_flank,    EvalSfRooksOneFlank,          37,    18,    64)        \
    E(sf_queen_base,         EvalSfQueenBase,             288,   144,   512)        \
    E(sf_queen_minor,        EvalSfQueenMinor,             24,    12,    48)        \
    E(sf_default_base,       EvalSfDefaultBase,           303,   144,   512)        \
    E(sf_default_pawn,       EvalSfDefaultPawn,            58,    28,   112)        \
    /* The pawnless scaler's two non-draw steps, of 256.                      */  \
    E(pawnless_low,          EvalPawnlessLow,              15,     4,    32)        \
    E(pawnless_high,         EvalPawnlessHigh,             58,    28,   112)        \
    /* The mate drive's centre and king-distance weights, in eighths.         */  \
    E(drive_centre,          EvalDriveCentre,              40,    20,    80)        \
    E(drive_distance,        EvalDriveDistance,            32,    16,    64)

// The knobs, which the evaluation's parameter vector holds: an array element
// or a scalar field of EvalParams, its default the compiled vector's.
// KA(UciName, field, index, min, max) and KS(UciName, field, min, max).
#define BASILISK_EVAL_KNOBS(KA, KS)                                                 \
    KA(EvalKingAttackWeight2, king_attack_weight,  2,  25,  102)                    \
    KA(EvalKingAttackWeight3, king_attack_weight,  3,  11,   46)                    \
    KA(EvalKingAttackWeight4, king_attack_weight,  4,   5,   20)                    \
    KA(EvalKingAttackWeight5, king_attack_weight,  5,  21,   84)                    \
    KA(EvalSafeCheck4,        safe_check,          4,   0, 1148)                    \
    KA(EvalSafeCheck5,        safe_check,          5,   0, 2054)                    \
    KA(EvalSafeCheck6,        safe_check,          6,   0, 1338)                    \
    KA(EvalSafeCheck7,        safe_check,          7,   0,  872)                    \
    KA(EvalSafeCheck8,        safe_check,          8,   0, 1466)                    \
    KA(EvalSafeCheck9,        safe_check,          9,   0, 1896)                    \
    KA(EvalSafeCheck10,       safe_check,         10,   0, 1082)                    \
    KA(EvalSafeCheck11,       safe_check,         11,   0, 1712)                    \
    KS(EvalKdWeakRing,        kd_weak_ring,           52,  208)                     \
    KS(EvalKdUnsafeChecks,    kd_unsafe_checks,        0,  300)                     \
    KS(EvalKdBlockers,        kd_blockers,             0,  200)                     \
    KS(EvalKdKingAttacks,     kd_king_attacks,         0,  150)                     \
    KS(EvalKdFlankAttack,     kd_flank_attack,         0,   64)                     \
    KS(EvalKdNoQueen,         kd_no_queen,             0, 1800)                     \
    KS(EvalKdKnightDefender,  kd_knight_defender,      0,  500)                     \
    KS(EvalKdShelter,         kd_shelter,              0,  128)                     \
    KS(EvalKdFlankDefence,    kd_flank_defence,        0,   40)                     \
    KS(EvalKdOffset,          kd_offset,            -100,  200)                     \
    KS(EvalSpaceWeight,       space_weight,            7,   30)

// What the search's margins are measured against: the conversion from the
// form's units to centipawns, in 1024ths, and the side to move's value. They
// are options for a tune of the search, not part of the evaluation's own
// surface above, so they have their own letters.
// J(field, UciName, value, min, max) and JS(UciName, field, min, max).
#define BASILISK_EVAL_JOINT(J, JS)                                                  \
    J(conversion_s,          EvalScale,                   620,   465,   775)        \
    JS(EvalTempo,             tempo,                   8,   72)

#define BASILISK_EVAL_NO_FIELD(uci, field, lo, hi)

struct EvalStructure {
#define BASILISK_EVAL_STRUCTURE_FIELD(field, uci, seed, lo, hi) int field = seed;
    BASILISK_EVAL_STRUCTURE(BASILISK_EVAL_STRUCTURE_FIELD)
    BASILISK_EVAL_JOINT(BASILISK_EVAL_STRUCTURE_FIELD, BASILISK_EVAL_NO_FIELD)
#undef BASILISK_EVAL_STRUCTURE_FIELD
};

// The compiled values, for compile-time proofs in every build.
inline constexpr EvalStructure kEvalStructureDefaults{};

#ifdef BASILISK_TUNE
// Set by UCI options (or a tool) between searches, never during one.
extern EvalStructure g_eval_structure;
#define EVS(field) (::g_eval_structure.field)
#else
// Each coordinate is a namespace-scope constant read as a prvalue, so the
// compiler sees exactly the number it replaced.
#define BASILISK_EVAL_STRUCTURE_CONST(field, uci, seed, lo, hi) inline constexpr int evs_##field = seed;
BASILISK_EVAL_STRUCTURE(BASILISK_EVAL_STRUCTURE_CONST)
BASILISK_EVAL_JOINT(BASILISK_EVAL_STRUCTURE_CONST, BASILISK_EVAL_NO_FIELD)
#undef BASILISK_EVAL_STRUCTURE_CONST
#define EVS(field) (int(::evs_##field))
#endif

#ifdef BASILISK_TUNE
#include <string>
#include <vector>

// The evaluation's tune options, for the UCI option list: one
// "option name ... type spin ..." line each, the default the compiled one.
std::string eval_tune_option_lines();

// Applies an evaluation tune option by its lower-case name, clamped to its
// range, and clears what a cached evaluation computed with the old value.
// Returns false when the name is not one of them.
bool set_eval_tune_option(const std::string& name_lower, int value);

// Every evaluation tune option's name, seed, minimum and maximum, in table
// order (the structure coordinates, the knobs, then the joint tune's two).
struct EvalTuneOption {
    std::string name;
    int seed, min, max;
};
std::vector<EvalTuneOption> eval_tune_options();
#endif
