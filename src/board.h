#pragma once

// The board: where the pieces stand, what the rules remember, and what one
// position's queries share.
//
// Three things live apart, each in its own cache lines:
//   - the placement (type and colour bitboards, a byte mailbox), changed in
//     place by make and changed back by unmake;
//   - a State per ply, written by make and left behind by unmake, which
//     therefore restores nothing. Its first line is what make computes. Its
//     second is filled on demand and serves every later query of the node:
//     the pieces that shield each king and the squares that check the enemy's;
//   - the key of every position since the board was set up, packed, for the
//     repetition tests.

#include "attacks.h"
#include "bitboard.h"
#include "constants.h"
#include "move.h"
#include "psq_table.h"
#include "types.h"
#include "zobrist.h"

#include <cassert>
#include <cstdint>
#include <expected>
#include <memory>
#include <string>

// A move list no position overflows: none has more than 218 legal moves. The
// generators write a few slots past the moves they count, so a position's
// maximum plus that overrun must fit.
struct MoveList {
    static constexpr int CAPACITY = 256;
    Move moves[CAPACITY];
    int  count = 0;
    void push(Move m) noexcept { moves[count++] = m; }
    void reset() noexcept { count = 0; }
    [[nodiscard]] int  size() const noexcept { return count; }
    [[nodiscard]] bool empty() const noexcept { return count == 0; }
    [[nodiscard]] Move operator[](int i) const noexcept { return moves[i]; }
    Move*       begin() noexcept { return moves; }
    Move*       end() noexcept { return moves + count; }
    [[nodiscard]] const Move* begin() const noexcept { return moves; }
    [[nodiscard]] const Move* end() const noexcept { return moves + count; }
};

class Board {
public:
    // Plies of search a copy has room for past its own history, so no node of
    // a search grows the stacks.
    static constexpr std::size_t SEARCH_HEADROOM = 2 * MAX_PLY;

    Board();
    Board(const Board& other);
    Board& operator=(const Board& other);
    Board(Board&&) noexcept = default;
    Board& operator=(Board&&) noexcept = default;
    ~Board() = default;

    // ---- Setting up -----------------------------------------------------------
    // Throws std::invalid_argument on a FEN try_set_fen refuses.
    void set_fen(const std::string& fen);
    // On failure the board is untouched and the error says why.
    // `validate_legal_position` also refuses a position whose side to move
    // could take the king, or is in check from more than two pieces.
    [[nodiscard]] std::expected<void, std::string>
    try_set_fen(const std::string& fen, bool validate_legal_position = false);
    [[nodiscard]] std::string get_fen() const;

    // One position without its history, for a caller that keeps millions.
    // Restoring it gives the same position at a fresh root.
    class PositionSnapshot;
    [[nodiscard]] PositionSnapshot snapshot_position() const noexcept;
    void restore_position(const PositionSnapshot& snapshot) noexcept;

    // ---- The placement ----------------------------------------------------------
    [[nodiscard]] Bitboard all_pieces() const noexcept { return by_type_[NO_PIECE_TYPE]; }
    [[nodiscard]] Bitboard occupancy_bb(int c) const noexcept { return by_color_[c]; }
    [[nodiscard]] Bitboard pieces(PieceType pt) const noexcept { return by_type_[pt]; }
    [[nodiscard]] Bitboard pieces(PieceType a, PieceType b) const noexcept { return by_type_[a] | by_type_[b]; }
    [[nodiscard]] Bitboard piece_bb(int c, int pt) const noexcept { return by_type_[pt] & by_color_[c]; }
    [[nodiscard]] Piece    piece_on(int sq) const noexcept { return Piece(mailbox_[sq]); }
    [[nodiscard]] Square   king_square(int c) const noexcept { return Square(king_sq_[c]); }
    [[nodiscard]] bool has_non_pawn_material(Color c) const noexcept {
        return (by_color_[c] & ~(by_type_[PAWN] | by_type_[KING])) != 0;
    }

    // ---- The state ----------------------------------------------------------------
    [[nodiscard]] Color    turn() const noexcept { return Color(stm_); }
    [[nodiscard]] Key      position_key() const noexcept { return *key_; }
    [[nodiscard]] Key      pawn_key_value() const noexcept { return st_->derived[PAWN_KEY]; }
    [[nodiscard]] Key      minor_key_value() const noexcept { return st_->derived[MINOR_KEY]; }
    [[nodiscard]] Key      nonpawn_key_value(Color c) const noexcept { return st_->derived[NONPAWN_KEY + int(c)]; }
    [[nodiscard]] Square   ep_square() const noexcept { return Square(st_->ep_sq); }
    [[nodiscard]] int      castling() const noexcept { return st_->castling; }
    [[nodiscard]] int      rule50_count() const noexcept { return st_->rule50; }
    [[nodiscard]] int      plies_since_null() const noexcept { return st_->since_null; }
    [[nodiscard]] int      fullmove() const noexcept { return int(st_->fullmove); }
    [[nodiscard]] Bitboard checking_pieces() const noexcept { return st_->checkers; }
    [[nodiscard]] bool     is_in_check() const noexcept { return st_->checkers != 0; }
    // What the last move captured: NO_PIECE after a quiet or null move, or on
    // a board just set up.
    [[nodiscard]] Piece    captured_piece() const noexcept { return Piece(st_->captured); }
    // The sums of PIECE_SQUARE over the pieces, valid only while
    // psq_generation() equals g_eval_tables_generation.
    [[nodiscard]] PieceSquareValue psq_sums() const noexcept { return st_->psq; }
    [[nodiscard]] int      psq_generation() const noexcept { return psq_gen_; }
    void rebuild_psq() noexcept;

    // Moves made, null moves included, since the board was set up, and the
    // moves there is room for.
    [[nodiscard]] std::size_t history_size() const noexcept { return std::size_t(key_ - keys_.get()); }
    [[nodiscard]] std::size_t history_capacity() const noexcept { return std::size_t(last_key_ - keys_.get()); }

    // ---- What a node's queries share ------------------------------------------------
    // The pieces of either colour that alone stand between c's king and an
    // enemy slider: c's own are pinned, the enemy's discover a check by
    // leaving the line.
    [[nodiscard]] Bitboard blockers(Color c) const noexcept {
        const State& st = *st_;
        if (!(st.known & (1 << c))) [[unlikely]]
            find_blockers(c);
        return st.node[blockers_slot(c)];
    }
    // The squares from which a piece of this type of the side to move gives
    // direct check; none for the king.
    [[nodiscard]] Bitboard check_squares(PieceType pt) const noexcept { return check_squares()[pt]; }
    // The same for every type, by type, PAWN to KING; the other slots hold
    // something else.
    [[nodiscard]] const Bitboard* check_squares() const noexcept {
        if (!(st_->known & CHECKS_KNOWN)) [[unlikely]]
            find_check_squares();
        return st_->node;
    }

    // ---- Attacks -----------------------------------------------------------------------
    // The pieces of both colours attacking sq through occ; a piece outside
    // occ may be among them.
    [[nodiscard]] Bitboard attackers_to(Square sq, Bitboard occ) const noexcept {
        return (PawnAttacks[WHITE][sq] & piece_bb(BLACK, PAWN))
             | (PawnAttacks[BLACK][sq] & piece_bb(WHITE, PAWN))
             | (KnightAttacks[sq] & by_type_[KNIGHT])
             | (KingAttacks[sq] & by_type_[KING])
             | (bishop_attacks(sq, occ) & pieces(BISHOP, QUEEN))
             | (rook_attacks(sq, occ) & pieces(ROOK, QUEEN));
    }
    [[nodiscard]] bool is_attacked_by(Square sq, Bitboard occ, Color by) const noexcept;

    // ---- Moves ------------------------------------------------------------------------------
    // Whether any 16 bits are a legal move here.
    [[nodiscard]] bool is_legal(Move m) const noexcept;
    // Whether a legal move gives check.
    [[nodiscard]] bool gives_check(Move m) const noexcept {
        DIAG_COUNT(++gives_check_calls_);
        return move_gives_check(m);
    }
    // Whether the exchange a legal move starts on its destination, each side
    // taking back with its least valuable piece that the pins allow, ends at
    // `threshold` or more for the mover.
    [[nodiscard]] bool see_ge(Move m, int threshold) const noexcept;

    // The legal moves, in Stockfish's order (movegen.cpp says which).
    void gen_legal(MoveList& list) const noexcept;
    // How many there are, without writing them.
    [[nodiscard]] int count_legal() const noexcept;
    // The capture stage: captures, en passant and queen promotions.
    void gen_legal_captures(MoveList& list) const noexcept;
    // The rest. `danger` is every square the enemy attacks with our king off
    // the board, for a caller that has it.
    void gen_legal_quiets(MoveList& list, const Bitboard* danger = nullptr) const noexcept;

    // Plays a legal move. `on_key` is called with the new position's key as
    // soon as it is known, before the rest of the work, and once more if an
    // en-passant square then changes it.
    template<class OnKey>
    void make_move(Move m, OnKey&& on_key) noexcept;
    void make_move(Move m) noexcept { make_move(m, [](Key) {}); }
    void unmake_move(Move m) noexcept;
    void make_null_move() noexcept;
    void unmake_null_move() noexcept;
    // The key after a null move.
    [[nodiscard]] Key key_after_null() const noexcept { return *key_ ^ Zobrist::SideKey ^ Zobrist::EpKeys[st_->ep_sq]; }

    // ---- Draws ------------------------------------------------------------------------------
    // By the rules the search plays: dead material, rule 50 with mate taking
    // precedence, or a repetition (is_repetition).
    [[nodiscard]] bool is_draw(int search_ply) const noexcept {
        return is_insufficient_material() || rule50_draw() || is_repetition(search_ply);
    }
    // For a caller outside a search: any earlier occurrence counts.
    [[nodiscard]] bool is_draw() const noexcept;
    [[nodiscard]] bool rule50_draw() const noexcept {
        return st_->rule50 >= 100 && (!st_->checkers || count_legal() != 0);
    }
    [[nodiscard]] bool is_insufficient_material() const noexcept {
        return !(by_type_[PAWN] | by_type_[ROOK] | by_type_[QUEEN]) && minors_cannot_mate();
    }
    // The position occurred once after the root, or twice in all, since the
    // last irreversible move.
    [[nodiscard]] bool is_repetition(int search_ply) const noexcept;
    // Some position since the last irreversible move occurred twice.
    [[nodiscard]] bool has_repeated() const noexcept;
    // The side to move has a reversible move back to an earlier position,
    // found without generating moves: a draw when that position lies within
    // search_ply plies, otherwise only when it had already repeated.
    [[nodiscard]] bool upcoming_repetition(int search_ply) const noexcept;

    // Checks every redundant fact against a fresh computation; on failure
    // names the first wrong one on stderr.
    [[nodiscard]] bool assert_ok() const;

    // The castling rights left when a move has touched both squares.
    [[nodiscard]] static constexpr int rights_after(int rights, Square from, Square to) noexcept {
        return rights & RIGHTS_KEPT.of[from] & RIGHTS_KEPT.of[to];
    }

    // ---- Call counts, in Tune and Diag builds --------------------------------------------
    void reset_diag_counters() const noexcept { see_ge_calls_ = gives_check_calls_ = 0; }
    [[nodiscard]] int64_t see_ge_call_count() const noexcept { return see_ge_calls_; }
    [[nodiscard]] int64_t gives_check_call_count() const noexcept { return gives_check_calls_; }

private:
    // The keys kept beside the position's own, in one vector: a piece's key
    // enters those its row of KEY_MASKS allows.
    enum : int { PAWN_KEY = 0, MINOR_KEY = 1, NONPAWN_KEY = 2 };
    typedef Key KeyQuad __attribute__((vector_size(32), may_alias));
    static constexpr auto KEY_MASKS = [] {
        struct Table { alignas(32) Key row[Zobrist::PIECE_CODES][4]; } t{};
        for (int c = 0; c < NCOLORS; ++c)
            for (int pt = PAWN; pt < KING; ++pt) {
                Key* const row = t.row[c * 8 + pt];
                row[PAWN_KEY]        = pt == PAWN ? ~Key(0) : 0;
                row[MINOR_KEY]       = pt == KNIGHT || pt == BISHOP ? ~Key(0) : 0;
                row[NONPAWN_KEY + c] = pt != PAWN ? ~Key(0) : 0;
            }
        return t;
    }();
    // By reference: without AVX a vector this wide has no stable way of being
    // passed or returned, and GCC refuses it.
    static void toggle_derived(KeyQuad& keys, int piece, Key k) noexcept {
        keys ^= KeyQuad{k, k, k, k} & reinterpret_cast<const KeyQuad&>(KEY_MASKS.row[piece]);
    }

    static constexpr auto RIGHTS_KEPT = [] {
        struct Table { std::uint8_t of[SQUARE_NB]; } t{};
        for (std::uint8_t& kept : t.of)
            kept = ALL_CASTLING;
        t.of[A1] = ALL_CASTLING ^ WQ_CASTLE;
        t.of[H1] = ALL_CASTLING ^ WK_CASTLE;
        t.of[E1] = BK_CASTLE | BQ_CASTLE;
        t.of[A8] = ALL_CASTLING ^ BQ_CASTLE;
        t.of[H8] = ALL_CASTLING ^ BK_CASTLE;
        t.of[E8] = WK_CASTLE | WQ_CASTLE;
        return t;
    }();

    // The exchange test's own values.
    static constexpr int SEE_VALUE[PIECE_TYPE_NB] = {0, 100, 300, 300, 500, 900, 20000};

    static constexpr int CHECKS_KNOWN = 4;
    // node[PAWN..QUEEN] are the check squares by type and node[KING] is
    // empty; the two kings' blockers take the slots on either side.
    static constexpr int blockers_slot(int c) noexcept { return c * 7; }

    struct alignas(64) State {
        // Written by make.
        alignas(32) Key  derived[4];
        Bitboard         checkers;
        PieceSquareValue psq;
        std::uint16_t    rule50;
        std::uint16_t    since_null;
        std::uint32_t    fullmove;
        std::uint8_t     castling;
        std::uint8_t     ep_sq;
        std::uint8_t     captured;
        // Which of the facts below are known: bit c the blockers of c's king,
        // CHECKS_KNOWN the check squares.
        mutable std::uint8_t known;
        // Filled on demand.
        alignas(64) mutable Bitboard node[8];
    };
    static_assert(sizeof(State) == 128);

    alignas(64) Bitboard by_type_[8];   // [NO_PIECE_TYPE] is every piece
    Bitboard     by_color_[NCOLORS];
    State*       st_  = nullptr;        // this position's
    Key*         key_ = nullptr;
    Key*         last_key_ = nullptr;   // the last slot a make may fill
    std::uint8_t king_sq_[NCOLORS];
    std::uint8_t stm_ = WHITE;
    int          psq_gen_ = -1;
    alignas(64) std::uint8_t mailbox_[SQUARE_NB];
    std::unique_ptr<State[]> states_;
    std::unique_ptr<Key[]>   keys_;
    mutable int64_t see_ge_calls_ = 0;
    mutable int64_t gives_check_calls_ = 0;

    void allocate(std::size_t slots);
    void grow();
    void find_blockers(Color c) const noexcept;
    void find_check_squares() const noexcept;
    [[nodiscard]] bool move_gives_check(Move m) const noexcept;
    [[nodiscard]] bool special_gives_check(Move m) const noexcept;
    template<bool BackRank>
    [[nodiscard]] bool see_exchange(Square to, Bitboard occ, int swap) const noexcept;
    [[nodiscard]] bool ep_capture_legal(Square ep, Color capturer) const noexcept;
    [[nodiscard]] bool ep_capture_legal_from(Square from, Square ep, Color capturer) const noexcept;
    [[nodiscard]] bool minors_cannot_mate() const noexcept;
    void make_special(Move m) noexcept;
    void unmake_special(Move m) noexcept;
    bool set_ep_square(Square ep) noexcept;
    void put(Piece p, Square s) noexcept;
    void take(Square s) noexcept;
    void shift_piece(Square from, Square to) noexcept;

    template<Color Us, bool Captures, bool Quiets, bool InCheck, bool Count>
    Move* generate(Move* out, const Bitboard* danger) const noexcept;
    template<Color Us>
    Move* generate_both(Move* out) const noexcept;
    template<Color Us, class Fn>
    void each_piece(Bitboard pinned, Fn&& fn) const noexcept;
    template<Color Us, bool Captures, bool Quiets, bool InCheck, bool Count>
    Move* generate_pawns(Move* out, Bitboard pinned, Bitboard blocks) const noexcept;
    template<Color Us>
    [[nodiscard]] Bitboard safe_king_targets(Bitboard targets, const Bitboard* danger) const noexcept;
    template<Color Us, bool Count>
    Move* generate_castling(Move* out, const Bitboard* danger) const noexcept;
};

class Board::PositionSnapshot {
    friend class Board;
    Bitboard     by_type[8];
    Bitboard     by_color[NCOLORS];
    Key          key;
    std::uint8_t king_sq[NCOLORS];
    std::uint8_t stm;
    std::uint8_t mailbox[SQUARE_NB];
    State        state;
};

// ---- The hot paths, inlined in their callers ----------------------------------------

inline bool Board::move_gives_check(Move m) const noexcept {
    if (move_type(m) != NORMAL) [[unlikely]]
        return special_gives_check(m);
    const Square from = from_sq(m), to = to_sq(m);
    if (check_squares(type_of(piece_on(from))) & sq_bb(to))
        return true;
    // A piece that alone shields their king from our slider discovers the
    // check unless it stays on the line.
    const Color them = ~turn();
    return (blockers(them) & sq_bb(from)) && !(BB_LINE[king_square(them)][from] & sq_bb(to));
}

template<class OnKey>
inline void Board::make_move(Move m, OnKey&& on_key) noexcept {
    if (key_ == last_key_) [[unlikely]]
        grow();
    if (move_type(m) != NORMAL) [[unlikely]] {
        make_special(m);
        on_key(*key_);
        return;
    }
    const Square from = from_sq(m), to = to_sq(m);
    const int us = stm_, them = us ^ 1;
    const int piece = mailbox_[from], captured = mailbox_[to];
    const State& st = *st_;
    State& child = st_[1];

    // Every step up to the placement is free of branches on what the move is:
    // an empty square's keys and values are zero.
    const int castling = rights_after(st.castling, from, to);
    const Key moved = Zobrist::PieceKeys[piece][from] ^ Zobrist::PieceKeys[piece][to];
    const Key taken = Zobrist::PieceKeys[captured][to];
    const Key key = *key_ ^ Zobrist::SideKey ^ moved ^ taken ^ Zobrist::EpKeys[st.ep_sq]
                  ^ Zobrist::CastlingKeys[st.castling] ^ Zobrist::CastlingKeys[castling];
    on_key(key);

    // The checkers, from what the parent's queries share.
    const Bitboard from_bb = sq_bb(from), to_bb = sq_bb(to);
    Bitboard checkers = check_squares(type_of(Piece(piece))) & to_bb;
    const bool discovers = blockers(Color(them)) & from_bb;

    key_[1] = key;
    KeyQuad derived = reinterpret_cast<const KeyQuad&>(st.derived);
    toggle_derived(derived, piece, moved);
    toggle_derived(derived, captured, taken);
    reinterpret_cast<KeyQuad&>(child.derived) = derived;
    child.psq.mg = st.psq.mg + PIECE_SQUARE[piece][to].mg - PIECE_SQUARE[piece][from].mg - PIECE_SQUARE[captured][to].mg;
    child.psq.eg = st.psq.eg + PIECE_SQUARE[piece][to].eg - PIECE_SQUARE[piece][from].eg - PIECE_SQUARE[captured][to].eg;
    const bool pawn = type_of(Piece(piece)) == PAWN;
    child.rule50     = std::uint16_t(pawn || captured ? 0 : st.rule50 + 1);
    child.since_null = std::uint16_t(st.since_null + 1);
    child.fullmove   = st.fullmove + std::uint32_t(us);
    child.castling   = std::uint8_t(castling);
    child.ep_sq      = SQ_NONE;
    child.captured   = std::uint8_t(captured);
    child.known      = 0;

    // The placement. A capture leaves the total occupancy of `to` alone; on
    // an empty square type 0, the total, takes the toggle instead.
    const Bitboard move_bb = from_bb | to_bb;
    by_type_[NO_PIECE_TYPE] ^= from_bb;
    by_type_[type_of(Piece(captured))] ^= to_bb;
    by_type_[type_of(Piece(piece))] ^= move_bb;
    by_color_[us] ^= move_bb;
    by_color_[them] &= ~to_bb;
    mailbox_[from] = NO_PIECE;
    mailbox_[to]   = std::uint8_t(piece);
    if (type_of(Piece(piece)) == KING)
        king_sq_[us] = std::uint8_t(to);

    stm_ = std::uint8_t(them);
    ++st_;
    ++key_;
    if (discovers) [[unlikely]]
        checkers = attackers_to(king_square(them), all_pieces()) & by_color_[us];
    child.checkers = checkers;

    if (pawn && (from ^ to) == 16) [[unlikely]] {
        const Square ep = Square((from + to) / 2);
        if ((PawnAttacks[us][ep] & piece_bb(them, PAWN)) && set_ep_square(ep))
            on_key(*key_);
    }
}

inline void Board::unmake_move(Move m) noexcept {
    assert(history_size() > 0);
    if (move_type(m) != NORMAL) [[unlikely]] {
        unmake_special(m);
        return;
    }
    const Square from = from_sq(m), to = to_sq(m);
    const int captured = st_->captured, piece = mailbox_[to];
    const int them = stm_, us = them ^ 1;
    const Bitboard from_bb = sq_bb(from), to_bb = sq_bb(to), move_bb = from_bb | to_bb;
    by_type_[NO_PIECE_TYPE] ^= from_bb;
    by_type_[type_of(Piece(captured))] ^= to_bb;
    by_type_[type_of(Piece(piece))] ^= move_bb;
    by_color_[us] ^= move_bb;
    by_color_[them] |= captured ? to_bb : 0;
    mailbox_[to]   = std::uint8_t(captured);
    mailbox_[from] = std::uint8_t(piece);
    if (type_of(Piece(piece)) == KING)
        king_sq_[us] = std::uint8_t(from);
    stm_ = std::uint8_t(us);
    --st_;
    --key_;
}

// Most exchanges are settled by what the move wins and risks; the rest are
// played out in see.cpp.
inline bool Board::see_ge(Move m, int threshold) const noexcept {
    DIAG_COUNT(++see_ge_calls_);
    const Square from = from_sq(m), to = to_sq(m);
    const PieceType mover = type_of(piece_on(from));

    // What the move wins at once. Nobody can take back a king that has moved,
    // and its castling wins nothing.
    int gain = SEE_VALUE[type_of(piece_on(to))] - threshold;
    Bitboard occ = (all_pieces() ^ sq_bb(from)) & ~sq_bb(to);
    PieceType stands = mover;
    if (move_type(m) != NORMAL) [[unlikely]] {
        if (move_type(m) == EN_PASSANT) {
            gain += SEE_VALUE[PAWN];
            occ ^= sq_bb(to - pawn_push(turn()));
        } else if (move_type(m) == PROMOTION) {
            stands = promo_type(m);
            gain += SEE_VALUE[stands] - SEE_VALUE[PAWN];
        }
    }
    if (gain < 0)
        return false;
    if (mover == KING)
        return true;

    // `swap` is what the side to take back stands to win by it. Losing the
    // piece on `to` costs a promotion as well when a pawn retakes on a back
    // rank, so the test cannot end here on one.
    const int swap = SEE_VALUE[stands] - gain;
    if (rank_of(to) == RANK_1 || rank_of(to) == RANK_8) [[unlikely]]
        return see_exchange<true>(to, occ, swap);
    return swap <= 0 || see_exchange<false>(to, occ, swap);
}
