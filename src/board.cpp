#include "board.h"

#include <algorithm>
#include <array>
#include <cctype>
#include <cstdio>
#include <cstring>
#include <optional>
#include <sstream>
#include <stdexcept>
#include <string_view>
#include <utility>

// The table the board's sums are kept over; init_eval_tables() bakes it.
PieceSquareValue PIECE_SQUARE[PIECE_NB][SQUARE_NB];
int g_eval_tables_generation = 0;

// ---- The stacks ------------------------------------------------------------------

// Positions a fresh board has room for; a longer game grows the stacks.
static constexpr std::size_t FIRST_SLOTS = 256;

void Board::allocate(std::size_t slots) {
    states_   = std::make_unique_for_overwrite<State[]>(slots);
    keys_     = std::make_unique_for_overwrite<Key[]>(slots);
    last_key_ = keys_.get() + slots - 1;
}

void Board::grow() {
    const std::size_t size = history_size();
    const std::unique_ptr<State[]> states = std::move(states_);
    const std::unique_ptr<Key[]>   keys   = std::move(keys_);
    allocate(2 * (size + 1));
    std::memcpy(states_.get(), states.get(), (size + 1) * sizeof(State));
    std::memcpy(keys_.get(), keys.get(), (size + 1) * sizeof(Key));
    st_  = states_.get() + size;
    key_ = keys_.get() + size;
}

Board::Board() {
    allocate(FIRST_SLOTS);
    set_fen(std::string(startPosition));
}

Board::Board(const Board& other) { *this = other; }

Board& Board::operator=(const Board& other) {
    if (this == &other)
        return *this;
    const std::size_t size = other.history_size();
    if (!keys_ || history_capacity() < size + SEARCH_HEADROOM)
        allocate(std::max(FIRST_SLOTS, size + SEARCH_HEADROOM + 1));

    std::copy(std::begin(other.by_type_), std::end(other.by_type_), by_type_);
    std::copy(std::begin(other.by_color_), std::end(other.by_color_), by_color_);
    std::copy(std::begin(other.mailbox_), std::end(other.mailbox_), mailbox_);
    std::copy(std::begin(other.king_sq_), std::end(other.king_sq_), king_sq_);
    stm_     = other.stm_;
    psq_gen_ = other.psq_gen_;

    // What a node's queries found stays behind: another thread may be reading
    // `other`, and would be filling it.
    for (std::size_t i = 0; i <= size; ++i) {
        const State& from = other.states_[i];
        State& to = states_[i];
        std::copy(std::begin(from.derived), std::end(from.derived), to.derived);
        to.checkers   = from.checkers;
        to.psq        = from.psq;
        to.rule50     = from.rule50;
        to.since_null = from.since_null;
        to.fullmove   = from.fullmove;
        to.castling   = from.castling;
        to.ep_sq      = from.ep_sq;
        to.captured   = from.captured;
        to.known      = 0;
    }
    std::copy(other.keys_.get(), other.keys_.get() + size + 1, keys_.get());
    st_  = states_.get() + size;
    key_ = keys_.get() + size;
    reset_diag_counters();
    return *this;
}

// ---- Placing pieces, outside the hot path ------------------------------------------

void Board::put(Piece p, Square s) noexcept {
    const Bitboard bb = sq_bb(s);
    by_type_[NO_PIECE_TYPE] |= bb;
    by_type_[type_of(p)]    |= bb;
    by_color_[color_of(p)]  |= bb;
    mailbox_[s] = std::uint8_t(p);
    if (type_of(p) == KING)
        king_sq_[color_of(p)] = std::uint8_t(s);
}

void Board::take(Square s) noexcept {
    const Piece p = piece_on(s);
    const Bitboard bb = sq_bb(s);
    by_type_[NO_PIECE_TYPE] ^= bb;
    by_type_[type_of(p)]    ^= bb;
    by_color_[color_of(p)]  ^= bb;
    mailbox_[s] = NO_PIECE;
}

void Board::shift_piece(Square from, Square to) noexcept {
    const Piece p = piece_on(from);
    take(from);
    put(p, to);
}

// ---- FEN -------------------------------------------------------------------------------

void Board::set_fen(const std::string& fen) {
    if (auto r = try_set_fen(fen); !r)
        throw std::invalid_argument(r.error());
}

namespace {

constexpr std::string_view PIECE_LETTERS = ".PNBRQK..pnbrqk";

std::optional<int> parse_number(const std::string& token, int max_value) {
    if (token.empty())
        return std::nullopt;
    long long value = 0;
    for (char c : token) {
        if (c < '0' || c > '9')
            return std::nullopt;
        value = value * 10 + (c - '0');
        if (value > max_value)
            return std::nullopt;
    }
    return int(value);
}

using Mailbox = std::array<Piece, SQUARE_NB>;

std::expected<Mailbox, std::string> parse_placement(const std::string& field) {
    Mailbox board;
    board.fill(NO_PIECE);
    int rank = RANK_8, file = FILE_A, men = 0;
    for (char c : field) {
        if (c == '/') {
            if (file != FILE_NB)
                return std::unexpected("Invalid FEN. Rank ended before eight squares.");
            if (rank == RANK_1)
                return std::unexpected("Invalid FEN. Too many ranks.");
            --rank;
            file = FILE_A;
        } else if (c >= '1' && c <= '8') {
            file += c - '0';
            if (file > FILE_NB)
                return std::unexpected("Invalid FEN. Rank has too many squares.");
        } else {
            const std::size_t piece = c == '.' ? std::string_view::npos : PIECE_LETTERS.find(c);
            if (piece == std::string_view::npos)
                return std::unexpected(std::string("Invalid FEN. Invalid piece: ") + c);
            if (file >= FILE_NB)
                return std::unexpected("Invalid FEN. Rank has too many squares.");
            if (++men > 32)
                return std::unexpected("Invalid FEN. More than 32 pieces on the board.");
            board[std::size_t(make_square(File(file), Rank(rank)))] = Piece(piece);
            ++file;
        }
    }
    if (rank != RANK_1 || file != FILE_NB)
        return std::unexpected("Invalid FEN. Board state encoding ended before eight ranks.");
    return board;
}

// Why the men cannot have come from a game, or nullptr.
const char* impossible_men(const Mailbox& board) {
    int count[Zobrist::PIECE_CODES] = {};
    for (int s = 0; s < SQUARE_NB; ++s) {
        const Piece p = board[std::size_t(s)];
        ++count[p];
        const Rank r = rank_of(Square(s));
        if (p != NO_PIECE && type_of(p) == PAWN && (r == RANK_1 || r == RANK_8))
            return "Unsupported position. Pawns on the first or eighth rank.";
    }
    if (count[W_KING] != 1 || count[B_KING] != 1)
        return "Unsupported position. Incorrect number of kings.";
    if (count[W_PAWN] > 8)
        return "Unsupported position. WHITE has more than 8 pawns.";
    if (count[B_PAWN] > 8)
        return "Unsupported position. BLACK has more than 8 pawns.";
    // Every piece past the first set was once a pawn.
    const auto promoted = [&](Color c) {
        const auto over = [&](PieceType pt, int start) { return std::max(count[make_piece(c, pt)] - start, 0); };
        return over(KNIGHT, 2) + over(BISHOP, 2) + over(ROOK, 2) + over(QUEEN, 1);
    };
    if (promoted(WHITE) > 8 - count[W_PAWN])
        return "Unsupported position. Too many pieces for WHITE.";
    if (promoted(BLACK) > 8 - count[B_PAWN])
        return "Unsupported position. Too many pieces for BLACK.";
    return nullptr;
}

} // namespace

std::expected<void, std::string> Board::try_set_fen(const std::string& fen, bool validate_legal_position) {
    std::istringstream fields(fen);
    std::string placement, side, rights, ep, token;
    if (!(fields >> placement >> side >> rights >> ep))
        return std::unexpected("Invalid FEN. Expected at least four fields.");

    int rule50 = 0, fullmove = 1;
    if (fields >> token) {
        const auto n = parse_number(token, 32767);
        if (!n)
            return std::unexpected("Invalid FEN. Invalid halfmove clock.");
        rule50 = *n;
    }
    if (fields >> token) {
        const auto n = parse_number(token, 100000);
        if (!n)
            return std::unexpected("Invalid FEN. Invalid fullmove number.");
        fullmove = *n;
    }
    if (fields >> token)
        return std::unexpected("Invalid FEN. Too many fields.");

    const auto parsed = parse_placement(placement);
    if (!parsed)
        return std::unexpected(parsed.error());
    const Mailbox& board = *parsed;
    if (const char* why = impossible_men(board))
        return std::unexpected(why);

    if (side != "w" && side != "b")
        return std::unexpected("Invalid FEN. Invalid side to move.");
    const Color us = side == "w" ? WHITE : BLACK, them = ~us;

    int castling = NO_CASTLING;
    if (rights != "-")
        for (char c : rights) {
            const std::size_t i = std::string_view("KQkq").find(c);
            if (i == std::string_view::npos)
                return std::unexpected("Invalid FEN. Invalid castling rights.");
            castling |= 1 << i;
        }
    // A right whose king or rook has left home is dropped.
    const auto holds = [&](Square s, Piece p) { return board[std::size_t(s)] == p; };
    if (!holds(E1, W_KING) || !holds(H1, W_ROOK)) castling &= ~WK_CASTLE;
    if (!holds(E1, W_KING) || !holds(A1, W_ROOK)) castling &= ~WQ_CASTLE;
    if (!holds(E8, B_KING) || !holds(H8, B_ROOK)) castling &= ~BK_CASTLE;
    if (!holds(E8, B_KING) || !holds(A8, B_ROOK)) castling &= ~BQ_CASTLE;

    Square ep_sq = SQ_NONE;
    if (ep != "-") {
        if (ep.size() == 2 && ep[0] >= 'a' && ep[0] <= 'h' && ep[1] == (us == WHITE ? '6' : '3')) {
            ep_sq = make_square(File(ep[0] - 'a'), Rank(ep[1] - '1'));
            // The pawn stands past the square, and its origin is empty.
            if (!holds(ep_sq, NO_PIECE) || !holds(ep_sq + pawn_push(us), NO_PIECE)
                || !holds(ep_sq + pawn_push(them), make_piece(them, PAWN)))
                ep_sq = SQ_NONE;
        }
        if (ep_sq == SQ_NONE)
            return std::unexpected("Invalid FEN. Invalid en-passant square.");
    }

    if (validate_legal_position) {
        // On a board of its own, so that a refusal leaves this one as it was.
        Board probe;
        std::ranges::fill(probe.by_type_, Bitboard(0));
        std::ranges::fill(probe.by_color_, Bitboard(0));
        for (int s = 0; s < SQUARE_NB; ++s)
            if (board[std::size_t(s)] != NO_PIECE)
                probe.put(board[std::size_t(s)], Square(s));
        const auto attackers = [&](Color king, Color by) {
            return probe.attackers_to(probe.king_square(king), probe.all_pieces()) & probe.occupancy_bb(by);
        };
        if (attackers(them, us))
            return std::unexpected("Unsupported position. King can be captured.");
        if (popcount(attackers(us, them)) > 2)
            return std::unexpected("Unsupported position. Side to move is in check from more than two pieces.");
    }

    std::ranges::fill(by_type_, Bitboard(0));
    std::ranges::fill(by_color_, Bitboard(0));
    std::ranges::fill(mailbox_, std::uint8_t(NO_PIECE));
    st_  = states_.get();
    key_ = keys_.get();
    State& st = *st_;
    std::ranges::fill(st.derived, Key(0));
    Key key = us == BLACK ? Zobrist::SideKey : 0;
    for (int s = 0; s < SQUARE_NB; ++s) {
        const Piece p = board[std::size_t(s)];
        if (p == NO_PIECE)
            continue;
        put(p, Square(s));
        key ^= Zobrist::PieceKeys[p][s];
        reinterpret_cast<KeyQuad&>(st.derived) ^= derived_part(p, Zobrist::PieceKeys[p][s]);
    }
    stm_          = std::uint8_t(us);
    *key_         = key ^ Zobrist::CastlingKeys[castling];
    st.rule50     = std::uint16_t(rule50);
    st.since_null = 0;
    st.fullmove   = std::uint32_t(fullmove);
    st.castling   = std::uint8_t(castling);
    st.ep_sq      = SQ_NONE;
    st.captured   = NO_PIECE;
    st.known      = 0;
    st.checkers   = attackers_to(king_square(us), all_pieces()) & by_color_[them];
    rebuild_psq();
    // The square is part of the position only when a legal capture exists.
    if (ep_sq != SQ_NONE)
        set_ep_square(ep_sq);
    return {};
}

std::string Board::get_fen() const {
    std::string fen;
    for (int r = RANK_8; r >= RANK_1; --r) {
        int empty = 0;
        const auto flush = [&] {
            if (empty)
                fen += char('0' + empty);
            empty = 0;
        };
        for (int f = FILE_A; f <= FILE_H; ++f) {
            const Piece p = piece_on(make_square(File(f), Rank(r)));
            if (p == NO_PIECE) {
                ++empty;
                continue;
            }
            flush();
            fen += PIECE_LETTERS[std::size_t(p)];
        }
        flush();
        if (r > RANK_1)
            fen += '/';
    }
    fen += turn() == WHITE ? " w " : " b ";
    for (int i = 0; i < 4; ++i)
        if (castling() & (1 << i))
            fen += "KQkq"[i];
    if (!castling())
        fen += '-';
    fen += ' ';
    if (ep_square() == SQ_NONE) {
        fen += '-';
    } else {
        fen += char('a' + file_of(ep_square()));
        fen += char('1' + rank_of(ep_square()));
    }
    return fen + ' ' + std::to_string(rule50_count()) + ' ' + std::to_string(fullmove());
}

Board::PositionSnapshot Board::snapshot_position() const noexcept {
    PositionSnapshot s;
    std::ranges::copy(by_type_, s.by_type);
    std::ranges::copy(by_color_, s.by_color);
    std::ranges::copy(king_sq_, s.king_sq);
    std::ranges::copy(mailbox_, s.mailbox);
    s.stm   = stm_;
    s.key   = *key_;
    s.state = *st_;
    s.state.known = 0;
    return s;
}

void Board::restore_position(const PositionSnapshot& s) noexcept {
    std::ranges::copy(s.by_type, by_type_);
    std::ranges::copy(s.by_color, by_color_);
    std::ranges::copy(s.king_sq, king_sq_);
    std::ranges::copy(s.mailbox, mailbox_);
    stm_  = s.stm;
    st_   = states_.get();
    key_  = keys_.get();
    *st_  = s.state;
    *key_ = s.key;
    // No position before this one is on the stacks for the repetition tests.
    st_->since_null = 0;
    // A snapshot may outlive a rebake of the tables.
    rebuild_psq();
    reset_diag_counters();
}

void Board::rebuild_psq() noexcept {
    PieceSquareValue sum;
    for (int s = 0; s < SQUARE_NB; ++s) {
        sum.mg += PIECE_SQUARE[mailbox_[s]][s].mg;
        sum.eg += PIECE_SQUARE[mailbox_[s]][s].eg;
    }
    st_->psq = sum;
    psq_gen_ = g_eval_tables_generation;
}

// ---- The moves make_move's hot path leaves out -----------------------------------------

namespace {
// The rook's squares when the king castles to `king_to`.
constexpr std::pair<Square, Square> castling_rook(Square king_to) {
    return file_of(king_to) == FILE_G ? std::pair{king_to + EAST, king_to + WEST}
                                      : std::pair{king_to + WEST + WEST, king_to + EAST};
}
} // namespace

void Board::make_special(Move m) noexcept {
    const Square from = from_sq(m), to = to_sq(m);
    const Color us = turn(), them = ~us;
    const State& st = *st_;
    State& child = st_[1];

    Key key = *key_ ^ Zobrist::SideKey ^ Zobrist::EpKeys[st.ep_sq];
    KeyQuad derived = reinterpret_cast<const KeyQuad&>(st.derived);
    PieceSquareValue psq = st.psq;
    // Folds a piece appearing on a square, or leaving it, into the keys and sums.
    const auto fold = [&](Piece p, Square s, int sign) {
        const Key k = Zobrist::PieceKeys[p][s];
        key ^= k;
        derived ^= derived_part(p, k);
        psq.mg += sign * PIECE_SQUARE[p][s].mg;
        psq.eg += sign * PIECE_SQUARE[p][s].eg;
    };
    const auto move_piece = [&](Square a, Square b) {
        const Piece p = piece_on(a);
        fold(p, a, -1);
        fold(p, b, +1);
        shift_piece(a, b);
    };

    Piece captured = NO_PIECE;
    if (move_type(m) == CASTLING) {
        const auto [rook_from, rook_to] = castling_rook(to);
        move_piece(from, to);
        move_piece(rook_from, rook_to);
        child.rule50 = std::uint16_t(st.rule50 + 1);
    } else {
        const Square victim = move_type(m) == EN_PASSANT ? to - pawn_push(us) : to;
        captured = piece_on(victim);
        if (captured != NO_PIECE) {
            fold(captured, victim, -1);
            take(victim);
        }
        move_piece(from, to);
        if (move_type(m) == PROMOTION) {
            const Piece pawn = make_piece(us, PAWN), promoted = make_piece(us, promo_type(m));
            fold(pawn, to, -1);
            take(to);
            fold(promoted, to, +1);
            put(promoted, to);
        }
        child.rule50 = 0;
    }

    const int castling = rights_after(st.castling, from, to);
    key_[1] = key ^ Zobrist::CastlingKeys[st.castling] ^ Zobrist::CastlingKeys[castling];
    reinterpret_cast<KeyQuad&>(child.derived) = derived;
    child.psq        = psq;
    child.since_null = std::uint16_t(st.since_null + 1);
    child.fullmove   = st.fullmove + std::uint32_t(us);
    child.castling   = std::uint8_t(castling);
    child.ep_sq      = SQ_NONE;
    child.captured   = std::uint8_t(captured);
    child.known      = 0;
    stm_ = std::uint8_t(them);
    ++st_;
    ++key_;
    child.checkers = attackers_to(king_square(them), all_pieces()) & by_color_[us];
}

void Board::unmake_special(Move m) noexcept {
    const Square from = from_sq(m), to = to_sq(m);
    const Piece captured = captured_piece();
    stm_ ^= 1;
    const Color us = turn();
    if (move_type(m) == CASTLING) {
        const auto [rook_from, rook_to] = castling_rook(to);
        shift_piece(to, from);
        shift_piece(rook_to, rook_from);
    } else {
        take(to);
        put(make_piece(us, PAWN), from);
        if (captured != NO_PIECE)
            put(captured, move_type(m) == EN_PASSANT ? to - pawn_push(us) : to);
    }
    --st_;
    --key_;
}

// A null move is a fiction of the search, not a reversible move played: the
// rule-50 count stands still, and only the repetition tests' reach ends here.
void Board::make_null_move() noexcept {
    assert(!is_in_check());
    if (key_ == last_key_) [[unlikely]]
        grow();
    const State& st = *st_;
    State& child = st_[1];
    key_[1] = key_after_null();
    reinterpret_cast<KeyQuad&>(child.derived) = reinterpret_cast<const KeyQuad&>(st.derived);
    child.checkers   = 0;
    child.psq        = st.psq;
    child.rule50     = st.rule50;
    child.since_null = 0;
    child.fullmove   = st.fullmove;
    child.castling   = st.castling;
    child.ep_sq      = SQ_NONE;
    child.captured   = NO_PIECE;
    child.known      = 0;
    stm_ ^= 1;
    ++st_;
    ++key_;
}

void Board::unmake_null_move() noexcept {
    assert(history_size() > 0);
    stm_ ^= 1;
    --st_;
    --key_;
}

// ---- What a node's queries share ------------------------------------------------------

void Board::find_blockers(Color c) const noexcept {
    const Square k = king_square(c);
    Bitboard snipers = ((RookRays[k] & pieces(ROOK, QUEEN)) | (BishopRays[k] & pieces(BISHOP, QUEEN)))
                     & by_color_[~c];
    // The snipers do not shield the king from one another.
    const Bitboard others = all_pieces() ^ snipers;
    Bitboard found = 0;
    while (snipers) {
        const Bitboard between = BB_BETWEEN[k][pop_lsb(snipers)] & others;
        found |= more_than_one(between) ? 0 : between;
    }
    st_->node[blockers_slot(c)] = found;
    st_->known |= std::uint8_t(1 << c);
}

void Board::find_check_squares() const noexcept {
    const Color them = ~turn();
    const Square k = king_square(them);
    const Bitboard diagonals = bishop_attacks(k, all_pieces()), lines = rook_attacks(k, all_pieces());
    Bitboard* const node = st_->node;
    node[PAWN]   = PawnAttacks[them][k];
    node[KNIGHT] = KnightAttacks[k];
    node[BISHOP] = diagonals;
    node[ROOK]   = lines;
    node[QUEEN]  = diagonals | lines;
    node[KING]   = 0;
    st_->known |= CHECKS_KNOWN;
}

// ---- Attacks and checks ------------------------------------------------------------------

bool Board::is_attacked_by(Square sq, Bitboard occ, Color by) const noexcept {
    const Bitboard theirs = by_color_[by];
    if (((PawnAttacks[~by][sq] & by_type_[PAWN]) | (KnightAttacks[sq] & by_type_[KNIGHT])
         | (KingAttacks[sq] & by_type_[KING])) & theirs)
        return true;
    const Bitboard diagonal = pieces(BISHOP, QUEEN) & theirs, straight = pieces(ROOK, QUEEN) & theirs;
    return ((BishopRays[sq] & diagonal) && (bishop_attacks(sq, occ) & diagonal))
        || ((RookRays[sq] & straight) && (rook_attacks(sq, occ) & straight));
}

bool Board::special_gives_check(Move m) const noexcept {
    const Square from = from_sq(m), to = to_sq(m);
    const Color us = turn();
    const Square k = king_square(~us);
    Bitboard occ = (all_pieces() ^ sq_bb(from)) | sq_bb(to);
    Bitboard straight = pieces(ROOK, QUEEN) & by_color_[us], diagonal = pieces(BISHOP, QUEEN) & by_color_[us];
    if (move_type(m) == CASTLING) {
        const auto [rook_from, rook_to] = castling_rook(to);
        occ ^= sq_bb(rook_from) | sq_bb(rook_to);
        return (rook_attacks(rook_to, occ) & sq_bb(k)) != 0;
    }
    if (move_type(m) == EN_PASSANT) {
        if (PawnAttacks[us][to] & sq_bb(k))
            return true;
        occ ^= sq_bb(to - pawn_push(us));
    } else {
        const PieceType pt = promo_type(m);
        if (pt == KNIGHT && (KnightAttacks[to] & sq_bb(k)))
            return true;
        straight |= pt == ROOK || pt == QUEEN ? sq_bb(to) : 0;
        diagonal |= pt == BISHOP || pt == QUEEN ? sq_bb(to) : 0;
    }
    return (rook_attacks(k, occ) & straight) || (bishop_attacks(k, occ) & diagonal);
}

bool Board::is_legal(Move m) const noexcept {
    const Square from = from_sq(m), to = to_sq(m);
    const Color us = turn(), them = ~us;
    const Bitboard from_bb = sq_bb(from), to_bb = sq_bb(to);
    if (!(by_color_[us] & from_bb) || ((by_color_[us] | by_type_[KING]) & to_bb))
        return false;
    const PieceType pt = type_of(piece_on(from));
    const Bitboard occ = all_pieces();
    const Square k = king_square(us);

    if (move_type(m) != NORMAL) [[unlikely]] {
        // Castling and en passant are few, and the generator knows their rules.
        if (move_type(m) != PROMOTION) {
            if (pt != (move_type(m) == CASTLING ? KING : PAWN))
                return false;
            MoveList list;
            if (move_type(m) == CASTLING)
                gen_legal_quiets(list);
            else
                gen_legal_captures(list);
            return std::find(list.begin(), list.end(), m) != list.end();
        }
        if (pt != PAWN || relative_rank(us, from) != RANK_7)
            return false;
    }

    if (pt == PAWN) {
        if (move_type(m) == NORMAL && relative_rank(us, from) == RANK_7)
            return false;
        const int push = pawn_push(us), step = int(to) - int(from);
        const bool ok = (PawnAttacks[us][from] & to_bb) ? (by_color_[them] & to_bb) != 0
                      : step == push                    ? !(occ & to_bb)
                      : step == 2 * push                ? relative_rank(us, from) == RANK_2
                                                              && !(occ & (to_bb | sq_bb(from + push)))
                                                        : false;
        if (!ok)
            return false;
    } else if (pt == KING) {
        return (KingAttacks[from] & to_bb) && !is_attacked_by(to, occ ^ from_bb, them);
    } else {
        const Bitboard reach = pt == KNIGHT ? KnightAttacks[from]
                             : pt == BISHOP ? BishopRays[from]
                             : pt == ROOK   ? RookRays[from]
                                            : QueenRays[from];
        // No square lies between a knight's two.
        if (!(reach & to_bb) || (BB_BETWEEN[from][to] & occ))
            return false;
    }

    // Out of check, or answering the one check there is.
    if (const Bitboard checks = checking_pieces()) {
        if (more_than_one(checks) || !((checks | BB_BETWEEN[k][lsb(checks)]) & to_bb))
            return false;
    }
    // A pinned piece keeps its line; one off the king's lines is not pinned.
    return !(QueenRays[k] & from_bb) || !(blockers(us) & from_bb) || (BB_LINE[k][from] & to_bb);
}

// ---- En passant --------------------------------------------------------------------------------

// Whether `from` may take en passant on `ep`: both pawns leave their squares
// at once, so the king is tested against the board as it would then stand.
bool Board::ep_capture_legal_from(Square from, Square ep, Color capturer) const noexcept {
    const Color pusher = ~capturer;
    const Square k = king_square(capturer);
    const Bitboard pushed = sq_bb(ep + pawn_push(pusher));
    const Bitboard occ = (all_pieces() ^ sq_bb(from) ^ pushed) | sq_bb(ep);
    const Bitboard attackers = (rook_attacks(k, occ) & pieces(ROOK, QUEEN))
                             | (bishop_attacks(k, occ) & pieces(BISHOP, QUEEN))
                             | (KnightAttacks[k] & by_type_[KNIGHT])
                             | (PawnAttacks[capturer][k] & by_type_[PAWN] & ~pushed);
    return !(attackers & by_color_[pusher]);
}

bool Board::ep_capture_legal(Square ep, Color capturer) const noexcept {
    Bitboard candidates = PawnAttacks[~capturer][ep] & piece_bb(capturer, PAWN);
    while (candidates)
        if (ep_capture_legal_from(Square(pop_lsb(candidates)), ep, capturer))
            return true;
    return false;
}

// Records `ep` in this position and its key when the side to move has a legal
// capture there: the identity of a position is its legal moves, and a square
// nobody can use would split equal ones.
bool Board::set_ep_square(Square ep) noexcept {
    if (!ep_capture_legal(ep, turn()))
        return false;
    st_->ep_sq = std::uint8_t(ep);
    *key_ ^= Zobrist::EpKeys[ep];
    return true;
}

// ---- Draws -----------------------------------------------------------------------------------------

bool Board::has_legal_move() const noexcept {
    MoveList list;
    gen_legal(list);
    return !list.empty();
}

// No pawn, rook or queen is on the board.
bool Board::minors_cannot_mate() const noexcept {
    const Bitboard knights = by_type_[KNIGHT], bishops = by_type_[BISHOP];
    // Bare kings, or a lone knight.
    if (!bishops)
        return !more_than_one(knights);
    // Bishops alone, all on squares of one colour, however many and on
    // whichever side: no sequence of legal moves can mate (FIDE 5.2.2).
    constexpr Bitboard LIGHT_SQUARES = 0x55AA55AA55AA55AAULL;
    return !knights && (!(bishops & LIGHT_SQUARES) || !(bishops & ~LIGHT_SQUARES));
}

// Two plies back is never this position: each side has moved once since, and
// one move cannot restore a position. The scans start four plies back.
bool Board::is_repetition(int search_ply) const noexcept {
    const int reach = std::min(rule50_count(), plies_since_null());
    const Key key = *key_;
    bool seen = false;
    for (int d = 4; d <= reach; d += 2) {
        if (key_[-d] != key)
            continue;
        // Once is enough after the root; at the root or before it, twice.
        if (d < search_ply || seen)
            return true;
        seen = true;
    }
    return false;
}

bool Board::is_draw() const noexcept {
    if (is_insufficient_material() || rule50_draw())
        return true;
    const int reach = std::min(rule50_count(), int(history_size()));
    for (int d = 4; d <= reach; d += 2)
        if (key_[-d] == *key_)
            return true;
    return false;
}

bool Board::has_repeated() const noexcept {
    const int reach = std::min(rule50_count(), plies_since_null());
    for (int later = 0; later + 4 <= reach; ++later)
        for (int d = later + 4; d <= reach; d += 2)
            if (key_[-d] == key_[-later])
                return true;
    return false;
}

bool Board::upcoming_repetition(int search_ply) const noexcept {
    const int reach = std::min(rule50_count(), plies_since_null());
    if (reach < 3)
        return false;
    const Key key = *key_;
    // The opponent's moves since the position d plies back cancel exactly when
    // `other` is 0; what is left is then one move of ours.
    Key other = key ^ key_[-1] ^ Zobrist::SideKey;
    for (int d = 3; d <= reach; d += 2) {
        other ^= key_[-(d - 1)] ^ key_[-d] ^ Zobrist::SideKey;
        if (other)
            continue;
        const Key move_key = key ^ key_[-d];
        int slot = Zobrist::cuckoo_h1(move_key);
        if (Zobrist::Cuckoo[slot] != move_key)
            slot = Zobrist::cuckoo_h2(move_key);
        if (Zobrist::Cuckoo[slot] != move_key)
            continue;
        const Move m = Zobrist::CuckooMove[slot];
        if (BB_BETWEEN[from_sq(m)][to_sq(m)] & all_pieces())
            continue;
        if (d < search_ply)
            return true;
        // At the root or before it, that position must have repeated already.
        for (int k = d + 4; k <= reach; k += 2)
            if (key_[-k] == key_[-d])
                return true;
    }
    return false;
}

// ---- The consistency check ----------------------------------------------------------------------------

bool Board::assert_ok() const {
    const auto fail = [](const char* what) {
        std::fprintf(stderr, "Board::assert_ok FAILED: %s\n", what);
        return false;
    };

    Bitboard by_type[PIECE_TYPE_NB] = {}, by_color[NCOLORS] = {};
    Key key = 0, derived[4] = {};
    PieceSquareValue psq;
    for (int s = 0; s < SQUARE_NB; ++s) {
        const Piece p = piece_on(s);
        if (p == NO_PIECE)
            continue;
        if (type_of(p) < PAWN || type_of(p) > KING || p >= PIECE_NB)
            return fail("mailbox holds no piece's code");
        by_type[NO_PIECE_TYPE] |= sq_bb(s);
        by_type[type_of(p)]    |= sq_bb(s);
        by_color[color_of(p)]  |= sq_bb(s);
        const Key k = Zobrist::PieceKeys[p][s];
        key ^= k;
        if (type_of(p) == PAWN) derived[PAWN_KEY] ^= k;
        if (type_of(p) == KNIGHT || type_of(p) == BISHOP) derived[MINOR_KEY] ^= k;
        if (type_of(p) != PAWN && type_of(p) != KING) derived[NONPAWN_KEY + int(color_of(p))] ^= k;
        psq.mg += PIECE_SQUARE[p][s].mg;
        psq.eg += PIECE_SQUARE[p][s].eg;
    }
    if (!std::equal(by_type, by_type + PIECE_TYPE_NB, by_type_)) return fail("type bitboards differ from the mailbox");
    if (!std::equal(by_color, by_color + NCOLORS, by_color_)) return fail("colour bitboards differ from the mailbox");
    for (int c = 0; c < NCOLORS; ++c) {
        if (popcount(piece_bb(c, KING)) != 1) return fail("side does not have exactly one king");
        if (king_square(c) != Square(lsb(piece_bb(c, KING)))) return fail("king square stale");
    }

    const Color us = turn(), them = ~us;
    if (attackers_to(king_square(them), all_pieces()) & by_color_[us])
        return fail("side-not-to-move king is in check");
    if (checking_pieces() != (attackers_to(king_square(us), all_pieces()) & by_color_[them]))
        return fail("checkers stale");

    constexpr struct { int right; Square king, rook; Color c; } CASTLES[] = {
        {WK_CASTLE, E1, H1, WHITE}, {WQ_CASTLE, E1, A1, WHITE}, {BK_CASTLE, E8, H8, BLACK}, {BQ_CASTLE, E8, A8, BLACK}};
    for (const auto& [right, king, rook, c] : CASTLES)
        if ((castling() & right)
            && (piece_on(king) != make_piece(c, KING) || piece_on(rook) != make_piece(c, ROOK)))
            return fail("castling right without king and rook at home");

    if (const Square ep = ep_square(); ep != SQ_NONE) {
        if (relative_rank(us, ep) != RANK_6) return fail("EP square off its rank");
        if (piece_on(ep - pawn_push(us)) != make_piece(them, PAWN)) return fail("EP square without a pushed pawn");
        if (piece_on(ep) != NO_PIECE) return fail("EP square is occupied");
        if (!ep_capture_legal(ep, us)) return fail("EP square nobody can capture on");
    }

    key ^= (us == BLACK ? Zobrist::SideKey : 0) ^ Zobrist::CastlingKeys[castling()] ^ Zobrist::EpKeys[ep_square()];
    if (key != position_key()) return fail("position key stale");
    if (!std::equal(derived, derived + 4, st_->derived)) return fail("pawn, minor or non-pawn key stale");
    // Sums built under older tables are never read.
    if (psq_gen_ == g_eval_tables_generation && (psq.mg != psq_sums().mg || psq.eg != psq_sums().eg))
        return fail("kept table sums stale");

    // What the node's queries found, against a walk over every sniper.
    for (int c = 0; c < NCOLORS; ++c) {
        if (!(st_->known & (1 << c)))
            continue;
        const Square k = king_square(c);
        Bitboard snipers = 0, expected = 0;
        for (Bitboard bb = by_color_[c ^ 1]; bb;) {
            const Square s = Square(pop_lsb(bb));
            const PieceType pt = type_of(piece_on(s));
            const bool straight = rank_of(s) == rank_of(k) || file_of(s) == file_of(k);
            if (BB_LINE[k][s] && (pt == QUEEN || pt == (straight ? ROOK : BISHOP)))
                snipers |= sq_bb(s);
        }
        for (Bitboard bb = snipers; bb;)
            if (const Bitboard b = BB_BETWEEN[k][pop_lsb(bb)] & all_pieces() & ~snipers; popcount(b) == 1)
                expected |= b;
        if (st_->node[blockers_slot(c)] != expected) return fail("king blockers stale");
    }
    if (st_->known & CHECKS_KNOWN) {
        const Square k = king_square(them);
        const Bitboard* const node = st_->node;
        if (node[PAWN] != PawnAttacks[them][k] || node[KNIGHT] != KnightAttacks[k]
            || node[BISHOP] != bishop_attacks(k, all_pieces()) || node[ROOK] != rook_attacks(k, all_pieces())
            || node[QUEEN] != queen_attacks(k, all_pieces()) || node[KING] != 0)
            return fail("check squares stale");
    }
    return true;
}
