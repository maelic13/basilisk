#include "history_core.h"

CoreHistoryTables::CoreHistoryTables()
    : continuation(make_large_page<ContinuationHistory>())
    , pawn(make_large_page<PawnHistory>())
    , cont_corr(make_large_page<ContinuationCorrection>()) {
#ifdef BASILISK_DIAGNOSTIC
    shadow = std::make_unique<CrossColourShadow>(
        size_t{HIST_PIECE_NB} * SQUARE_NB * PIECE_TYPE_NB,
        sizeof(ContinuationHistory::row) / sizeof(PieceToHistory) * ROW_CELLS,
        size_t{PawnHistory::MAX_BUCKETS} * ROW_CELLS,
        sizeof(ContinuationCorrection::row) / sizeof(PieceToCorrection) * CORR_ROW_CELLS);
#endif
    clear();
}

void CoreHistoryTables::clear() {
    fill_entries(main.entry, 0);
    fill_entries(capture.entry, 0);
    fill_entries(low_ply.entry, 0);
    tt_move.value = 0;
    for (auto& a : continuation->row)
        for (auto& b : a)
            for (auto& c : b)
                for (auto& row : c)
                    fill_entries(row.entry, 0);
    for (auto& bucket : pawn->bucket)
        fill_entries(bucket.entry, 0);
    fill_entries(pawn_corr, 0);
    fill_entries(minor_corr, 0);
    fill_entries(nonpawn_corr, 0);
    for (auto& a : cont_corr->row)
        for (auto& row : a)
            fill_entries(row.entry, 0);
    HIST_SHADOW(shadow->clear_cells());
}

void CoreHistoryTables::age(int main_num) {
    scale_entries(main.entry, main_num, 1024);
    fill_entries(low_ply.entry, KLIT(low_ply_refill));
}
