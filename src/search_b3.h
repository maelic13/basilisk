#pragma once

// Extension and proof-search arithmetic, kept free of the kernel so that tests
// read it directly.

#include "kernel_literals.h"
#include "move.h"
#include "search_types.h"
#include <algorithm>
#include <cstdint>

namespace b3 {

// A positive extension within the line's budget: the plies already taken
// along the line plus this one never exceed `budget` (the root depth). An
// extension past it is truncated, not refused; `truncated` says it was.
[[nodiscard]] inline int budget_extension(int extension, int ext_plies, int budget,
                                          bool& truncated) {
    truncated = false;
    if (extension <= 0)
        return extension;
    const int allowed = std::max(0, budget - ext_plies);
    if (extension > allowed) {
        truncated = true;
        return allowed;
    }
    return extension;
}

// Whether a node follows the previous iteration's PV: the root always; any
// other node when its parent did and the move made from the parent is the
// previous PV's move at the parent's ply.
[[nodiscard]] inline bool follow_pv(bool is_root, bool parent_follows, int ply,
                                    Move parent_move, const Move* prev_pv, int prev_pv_len) {
    if (is_root)
        return true;
    return parent_follows && ply - 1 < prev_pv_len && parent_move == prev_pv[ply - 1];
}

// The singular search's bound: the TT score less a margin of `per_ply` (more
// at a non-PV node near a PV) a ply of depth, in 1/63 of an evaluation unit.
[[nodiscard]] inline int singular_beta(int tt_score, int depth, bool tt_pv_off_pv, int per_ply,
                                       int tt_pv_per_ply) {
    return tt_score - (per_ply + tt_pv_per_ply * int(tt_pv_off_pv)) * depth / KLIT(sing_beta_den);
}

// The graded extension: one ply, a second when the exclusion search fell
// below the singular bound by more than `double_margin`, a third by more than
// `triple_margin`.
[[nodiscard]] inline int graded_extension(int value, int s_beta, int double_margin,
                                          int triple_margin) {
    return 1 + int(value < s_beta - double_margin) + int(value < s_beta - triple_margin);
}

// Multi-cut: the exclusion search's value clears the node's beta. Never on a
// decisive value.
[[nodiscard]] inline bool multicut_admits(int value, int beta, bool value_decisive) {
    return !value_decisive && value >= beta;
}

// The multi-cut's correction bonus: how far the exclusion search cleared the
// static eval, times the singular depth and `mult`, clamped to +-256. The
// products are 64-bit: in `int` they overflow from a singular depth of 54 and
// train the wrong way.
[[nodiscard]] inline int multicut_correction_bonus(int value, int static_eval, int s_depth,
                                                   int mult) {
    const int64_t product = to_fine_units(int64_t(value - static_eval)) * s_depth * mult / 1024;
    return int(std::clamp<int64_t>(product, -256, 256));
}

// The negative extension, when the move is neither singular nor a multi-cut:
// the TT score proves the node fails high, or the node is an expected cut.
[[nodiscard]] inline bool negative_extension(int tt_score, int beta, bool cut_node) {
    return tt_score >= beta || cut_node;
}

// Shuffling: a quiet move late in a reversible stretch whose piece has gone
// back and forth on this side's last moves. Such a line is not extended.
[[nodiscard]] inline bool is_shuffling(bool capture_stage, int rule50, int plies_from_null,
                                       int ply, Move m, Move prev2, Move prev4) {
    if (capture_stage || rule50 < KLIT(shuffle_rule50))
        return false;
    if (plies_from_null < KLIT(shuffle_null_plies) || ply < KLIT(shuffle_ply))
        return false;
    return from_sq(m) == to_sq(prev2) && from_sq(prev2) == to_sq(prev4);
}

// A deep iteration whose root score is decisive enough that the search
// drives for mate: singular extensions stand down.
[[nodiscard]] inline bool seek_mate(int root_depth, int root_score, int min_depth, int min_score) {
    return root_depth >= min_depth && (root_score >= min_score || root_score <= -min_score);
}

// Internal iterative reduction applies: a PV or cut node off the previous
// iteration's PV, not in check, at least `min_depth` deep, with no table move.
[[nodiscard]] inline bool iir_applies(bool is_pv, bool cut_node, bool in_check, bool follow_pv,
                                      int depth, int min_depth, bool has_tt_move) {
    return !in_check && !follow_pv && (is_pv || cut_node) && depth >= min_depth && !has_tt_move;
}

// No table cutoff from a rule-50 count of 96: the key does not carry the
// count, so a stored score may no longer hold.
[[nodiscard]] inline bool tt_cutoff_rule50_allows(int rule50) {
    return rule50 < KLIT(tt_rule50);
}

}  // namespace b3
