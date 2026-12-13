#include "move_picker_core.h"

#include <climits>
#include <utility>

void partial_insertion_sort(ScoredMove* begin, ScoredMove* end, int limit) {
    if (end - begin < 2)
        return;
    // The scores decide this scan at random, so it does not branch on them: each
    // move at or above the limit swaps into the prefix, and a move below it
    // swaps with itself. The prefix then holds its moves in arrival order.
    ScoredMove* sorted_end = begin;
    for (ScoredMove* p = begin + 1; p < end; ++p) {
        const ScoredMove tmp = *p;
        ScoredMove* const slot = sorted_end + 1;
        const bool above = tmp.score >= limit;
        ScoredMove* const swap_with = above ? slot : p;
        *p = *swap_with;
        *swap_with = tmp;
        sorted_end += above;
    }
    for (ScoredMove* p = begin + 1; p <= sorted_end; ++p) {
        const ScoredMove tmp = *p;
        ScoredMove* q = p;
        for (; q != begin && (q - 1)->score < tmp.score; --q)
            *q = *(q - 1);
        *q = tmp;
    }
}

int CoreMovePicker::root_ordering(Move m) const {
    int s = 0;
    if (root_->tablebase && !root_->tablebase->empty())
        s += root_tablebase_ordering_score(*root_->tablebase, m);
    if (root_->table)
        s += root_->table->ordering_score(m);
    return s;
}

int capture_order_score(const Board& board, const CoreHistoryTables& history, Move m) {
    const Square to = Square(to_sq(m));
    const int attacker = hist_piece(board.piece_on(from_sq(m)));
    const PieceType captured = move_type(m) == EN_PASSANT ? PAWN
                             : type_of(board.piece_on(to));
    HIST_SHADOW(history.shadow->read(ShadowTable::Capture,
                                     CoreHistoryTables::capture_cell(attacker, to, captured),
                                     board.turn()));
    return history.capture.entry[attacker][to][captured]
         + KLIT_SCALED(7 * HIST_PIECE_VALUE[captured], pick_capture_scale);
}

// Both scoring passes copy the list into the buffer from `at` as they go,
// leaving out the excluded move and a TT move already delivered, and return
// the new end.
int CoreMovePicker::score_captures(const MoveList& list, int at) {
    const Move played = tt_delivered_ ? tt_move_ : MOVE_NONE;
    for (Move m : list) {
        if (m == excluded_ || m == played)
            continue;
        moves_[at++] = {m, capture_order_score(board_, history_, m)};
    }
    return at;
}

int CoreMovePicker::score_quiets(const MoveList& list, int at, const Threats& threats) {
    const Color us = board_.turn();
    const Move played = tt_delivered_ ? tt_move_ : MOVE_NONE;
    const Bitboard* const checks = board_.check_squares();

    // A quiet move away from a square a cheaper enemy piece attacks escapes a
    // threat; one onto such a square walks into it. Pawns and kings have no
    // cheaper attacker that matters here.
    const Bitboard threat_by_lesser[PIECE_TYPE_NB] = {
        0, 0, threats.by_pawn, threats.by_pawn, threats.by_minor, threats.by_rook, 0};

    const auto& main = history_.main.entry[us];
    const auto& pawn = pawn_.entry;
    const auto &cont0 = cont_[0]->entry, &cont1 = cont_[1]->entry, &cont2 = cont_[2]->entry,
               &cont3 = cont_[3]->entry, &cont5 = cont_[5]->entry;
    const auto* low_ply = ply_ < LowPlyHistory::PLIES ? &history_.low_ply.entry[ply_] : nullptr;

    ScoredMove* out = moves_ + at;
    for (Move m : list) {
        if (m == excluded_ || m == played)
            continue;
        const Square from = from_sq(m), to = to_sq(m);
        const PieceType pt = type_of(board_.piece_on(from));
        const int hp = hist_piece(us, pt);

        int v = KLIT_SCALED(2 * main[from][to], pick_main_scale)
              + KLIT_SCALED(2 * pawn[hp][to], pick_pawn_scale)
              + cont0[hp][to] + cont1[hp][to]
              + KLIT_SCALED(cont2[hp][to] + cont3[hp][to] + cont5[hp][to], pick_cont_far_scale);
#ifdef BASILISK_DIAGNOSTIC
        history_.shadow->read(ShadowTable::Pawn, history_.pawn_cell(&pawn_, hp, to), us);
        for (int k : {0, 1, 2, 3, 5})
            history_.shadow->read(ShadowTable::Continuation,
                                  history_.continuation_cell(cont_[k], hp, to), us);
#endif

        if ((checks[pt] & sq_bb(to)) && board_.see_ge(m, -75))
            v += KLIT(pick_check_bonus);

        const Bitboard threat = threat_by_lesser[pt];
        v += KLIT_SCALED(HIST_PIECE_VALUE[pt] * 20, pick_threat_scale)
           * (int((threat >> from) & 1) - int((threat >> to) & 1));

        if (low_ply)
            v += KLIT_SCALED(8 * (*low_ply)[from][to], pick_low_ply_scale) / (1 + ply_);

        *out++ = {m, v};
    }
    return int(out - moves_);
}

void CoreMovePicker::add_root_ordering(int begin, int end) {
    for (int i = begin; i < end; ++i)
        moves_[i].score += root_ordering(moves_[i].move);
}

// Each stage falls into the next, so a call dispatches once: the stages,
// their order, their conditions and their reads of skip_quiets_ are those of
// a loop that re-entered the switch after every stage change.
Move CoreMovePicker::next() {
    last_src_ = Src::None;
    switch (stage_) {
        case Stage::TT:
            stage_ = Stage::CaptureInit;
            if (tt_move_ != excluded_ && table_move_usable(board_, tt_move_)) {
                tt_delivered_ = true;
                last_src_ = Src::TT;
                return tt_move_;
            }
            [[fallthrough]];

        case Stage::CaptureInit: {
            MoveList list;
            board_.gen_legal_captures(list);
            end_captures_ = score_captures(list, 0);
            if (root_)
                add_root_ordering(0, end_captures_);
            partial_insertion_sort(moves_, moves_ + end_captures_, INT_MIN);
            cur_ = end_bad_captures_ = 0;
            stage_ = Stage::GoodCapture;
            [[fallthrough]];
        }

        case Stage::GoodCapture:
            while (cur_ < end_captures_) {
                const ScoredMove sm = moves_[cur_];
                // The donor's threshold, score / 18 in its material units,
                // in this engine's SEE units (x 0.38): score / 47.
                if (board_.see_ge(sm.move, -sm.score / KLIT(pick_good_capture_div))) {
                    ++cur_;
                    last_src_ = Src::GoodTactical;
                    return sm.move;
                }
                std::swap(moves_[end_bad_captures_++], moves_[cur_]);
                ++cur_;
            }
            stage_ = Stage::QuietInit;
            [[fallthrough]];

        case Stage::QuietInit:
            end_quiets_ = end_captures_;
            if (!skip_quiets_) {
                MoveList list;
                const Threats threats = threats_against(board_, board_.turn());
                // Out of check no line passes through our king, so the squares
                // the enemy attacks are those our king may not step to.
                board_.gen_legal_quiets(list, board_.is_in_check() ? nullptr : &threats.all);
                end_quiets_ = score_quiets(list, end_captures_, threats);
                if (root_)
                    add_root_ordering(end_captures_, end_quiets_);
                partial_insertion_sort(moves_ + end_captures_, moves_ + end_quiets_,
                                       KLIT(pick_sort_limit) * depth_);
            }
            cur_ = end_captures_;
            stage_ = Stage::GoodQuiet;
            [[fallthrough]];

        case Stage::GoodQuiet:
            while (!skip_quiets_ && cur_ < end_quiets_) {
                const ScoredMove sm = moves_[cur_++];
                if (sm.score > KLIT(pick_good_quiet)) {
                    last_src_ = Src::Quiet;
                    return sm.move;
                }
            }
            cur_ = 0;
            stage_ = Stage::BadCapture;
            [[fallthrough]];

        case Stage::BadCapture:
            if (cur_ < end_bad_captures_) {
                last_src_ = Src::BadTactical;
                return moves_[cur_++].move;
            }
            cur_ = end_captures_;
            stage_ = Stage::BadQuiet;
            [[fallthrough]];

        case Stage::BadQuiet:
            while (!skip_quiets_ && cur_ < end_quiets_) {
                const ScoredMove sm = moves_[cur_++];
                if (sm.score <= KLIT(pick_good_quiet)) {
                    last_src_ = Src::Quiet;
                    return sm.move;
                }
            }
            stage_ = Stage::Done;
            [[fallthrough]];

        case Stage::Done:
            return MOVE_NONE;
    }
    std::unreachable();
}

#if defined(BASILISK_TUNE) || defined(BASILISK_DIAGNOSTIC)
Move CoreMovePicker::first_denied_quiet(ScoredMove* scratch) {
    // The quiets above the threshold come from the cursor on, then the rest
    // from the start of the quiets, after the captures set aside.
    const auto first_bad = [&](int from) {
        for (int i = from; i < end_quiets_; ++i)
            if (moves_[i].score <= KLIT(pick_good_quiet))
                return moves_[i].move;
        return MOVE_NONE;
    };
    switch (stage_) {
        case Stage::TT:
        case Stage::CaptureInit:
        case Stage::GoodCapture:
        case Stage::QuietInit: {
            CoreMovePicker quiets(*this);
            quiets.moves_ = scratch;
            quiets.skip_quiets_ = false;
            quiets.end_captures_ = quiets.end_bad_captures_ = 0;
            quiets.stage_ = Stage::QuietInit;
            return quiets.next();
        }
        case Stage::GoodQuiet:
            for (int i = cur_; i < end_quiets_; ++i)
                if (moves_[i].score > KLIT(pick_good_quiet))
                    return moves_[i].move;
            return first_bad(end_captures_);
        case Stage::BadCapture:
            return first_bad(end_captures_);
        case Stage::BadQuiet:
            return first_bad(cur_);
        case Stage::Done:
            return MOVE_NONE;
    }
    return MOVE_NONE;
}
#endif

bool ProbCutPicker::candidate(Move m) const {
    if (move_type(m) == PROMOTION)
        return promo_type(m) == QUEEN;
    return captures_piece(board_, m);
}

Move ProbCutPicker::next() {
    while (true) {
        switch (stage_) {
            case Stage::TT:
                stage_ = Stage::Init;
                if (tt_move_ != excluded_ && table_move_usable(board_, tt_move_)
                    && candidate(tt_move_)) {
                    tt_delivered_ = true;
                    if (board_.see_ge(tt_move_, threshold_))
                        return tt_move_;
                }
                break;

            case Stage::Init: {
                MoveList list;
                board_.gen_legal_captures(list);
                end_ = 0;
                for (Move m : list) {
                    if (m == excluded_ || (tt_delivered_ && m == tt_move_) || !candidate(m))
                        continue;
                    moves_[end_++] = {m, capture_order_score(board_, history_, m)};
                }
                partial_insertion_sort(moves_, moves_ + end_, INT_MIN);
                cur_ = 0;
                stage_ = Stage::Captures;
                break;
            }

            case Stage::Captures:
                while (cur_ < end_) {
                    const Move m = moves_[cur_++].move;
                    if (board_.see_ge(m, threshold_))
                        return m;
                }
                stage_ = Stage::Done;
                break;

            case Stage::Done:
                return MOVE_NONE;
        }
    }
}
