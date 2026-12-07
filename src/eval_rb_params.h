#pragma once

// The rebuilt evaluation's registry: every value its score reads, in the
// classical form's own units (a pawn is 124 in the middlegame and 206 in the
// endgame), with the reference's constants as the seed vector. Included by
// eval_params.h alone; the loader, the dumper and the trace read it through
// EVAL_PARAM_LIST.
//
// A slot the score is linear in is a fitted value. A knob enters through
// arithmetic the reference truncates (the imbalance's sixteenth), so the
// score is not linear in it. The structure constants no static fit prices
// (the phase limits, the lazy thresholds, the fixed non-pawn values) are not
// here: they live beside the code that reads them (eval_rb_common.h).

struct EvalParams {

    // ---- Material values [PieceType 0..6] -----------------------------------
    int mg_val[7] = { 0, 138, 851, 927, 1333, 2566, 0 };
    int eg_val[7] = { 0, 234, 829, 877, 1418, 2696, 0 };

    // ---- Piece-square tables: [PieceType - 1][square], White's view --------
    // Squares a1 = 0 to h8 = 63; init_eval_tables mirrors them for Black. The
    // reference's tables are file-symmetric for the pieces; these hold all 64
    // squares, so the seed is a point of the larger space.
    int pst_mg[6][64] = {
        // PAWN
        {    0,    0,    0,    0,    0,    0,    0,    0,
           -25,  -37,  -38,  -38,   -2,  -17,  -23,  -17,
           -57,  -69,  -60,  -62,  -25,  -29,  -52,  -60,
           -23,  -50,  -38,  -24,   -2,   -1,  -37,  -16,
            41,   11,    2,   -4,   25,   38,   19,   74,
            54,   -8,   -9,   38,   54,  -62,    0,   17,
           127,   67,   40,   72,  180,  -22,   10,   57,
             0,    0,    0,    0,    0,    0,    0,    0 },
        // KNIGHT
        { -140,  -62,  -71,  -43,  -30,  -54,  -88, -160,
           -74,  -89,  -30,  -27,  -19,  -34,  -19,  -49,
           -58,  -24,   -3,  -12,   10,    5,   10,  -38,
             4,   51,   59,   45,   59,   73,   87,   22,
            42,   42,   59,  121,   66,   99,   63,   93,
           -16,   40,   92,   94,  124,  143,   49,   37,
           -42,  -18,   75,  106,  123,  140,   59,  124,
          -306, -278,   -5,    4,   -3,  -82,  -46, -280 },
        // BISHOP
        {   15,   64,  -16,  -22,  -16,  -23,   28,  -69,
            72,  -13,   43,  -25,   -8,   12,   -6,  -26,
            13,   82,   -5,   36,    9,  -19,   16,   13,
             9,    7,   63,   48,   73,   35,   24,   34,
             9,   29,   47,   95,   48,   84,   21,   -8,
            23,   43,   -7,   45,   50,   43,   45,   70,
           -41,  -37,   60,   18,   20,   19,  -85,  -13,
           -60,  -12, -117, -203, -121, -243, -123, -154 },
        // ROOK
        {  -54,  -42,  -33,  -18,   -3,  -22,   -5,  -58,
           -59,  -48,  -29,  -11,    0,   11,   38,  -50,
           -82,  -48,  -30,  -28,   -2,   -6,   40,  -15,
           -64,  -46,  -26,  -32,  -30,  -36,   38,  -52,
           -49,   -5,   -2,   20,   20,   63,   52,   17,
           -30,   14,   42,   49,  108,  102,  113,   17,
           -18,  -16,   18,   46,    6,   65,   70,   26,
           -22,   21,  -14,    1,   -6,  -48,   35,   91 },
        // QUEEN
        {   15,  -15,  -15,   -6,    3,  -11,  -10,  -14,
           -18,   -8,   -7,    4,    3,   15,   36,   -6,
           -10,    2,    1,  -19,  -17,   28,   31,   23,
            -8,  -20,    5,   -6,   -3,    4,   29,   10,
           -19,   15,   -4,  -12,   -4,   11,  -16,    2,
             2,   22,   30,    7,  -35,    3,  -41,    6,
           -35,  -18,   11,    4,  -53,  -16,   17,   83,
           -90,   24,  -29,  -16, -112,    2,  132,   99 },
        // KING
        {  260,  320,  255,  205,  161,  163,  286,  266,
           305,  281,  189,  220,  199,  195,  276,  261,
           268,  318,  279,  228,  195,  213,  270,  223,
           242,  259,  126,   59,   69,   45,  129,   36,
           143,  171,   54,   13,   43,   92,   85,   70,
           153,  212,   60,   -4,   56,   48,   98,  157,
           159,  135,  114,  112,   36,   74,  132,  108,
            83,  130,   52,   -6,    3,   27,   90,   56 }
    };
    int pst_eg[6][64] = {
        // PAWN
        {    0,    0,    0,    0,    0,    0,    0,    0,
           -22,  -31,  -27,  -10,   -5,  -16,  -34,  -51,
           -28,  -31,  -27,  -24,  -22,  -12,  -30,  -40,
           -17,  -22,  -33,  -31,  -28,  -25,  -23,  -37,
             7,  -14,  -27,  -30,  -23,  -25,  -15,  -14,
            61,   43,   28,   22,   44,   45,   50,   45,
            42,   41,   59,   70,   81,   62,   49,   33,
             0,    0,    0,    0,    0,    0,    0,    0 },
        // KNIGHT
        {  -67,  -35,  -24,  -16,  -28,  -50,  -46,  -63,
           -24,    6,  -23,  -11,  -18,  -20,  -33,  -41,
           -21,   -5,   -6,   15,   16,  -13,  -26,  -27,
            10,   12,   23,   29,   41,   21,   17,   -1,
            17,   16,   32,   52,   45,   37,   25,    2,
            -9,   16,   30,   43,   32,   39,   24,  -12,
           -25,    9,   23,   52,   34,   -1,    5,   -9,
           -58,   16,   10,   19,   30,   11,  -10,  -63 },
        // BISHOP
        {  -40,  -26,  -13,  -17,  -12,  -24,  -44,  -65,
            -2,  -42,  -17,   -1,  -10,  -22,  -65,  -63,
             0,    5,  -17,    1,   13,  -25,  -22,  -23,
            -9,    7,   15,   17,   11,    5,    1,  -32,
             5,   13,    7,   30,   29,   12,   15,  -10,
             7,   21,    0,   19,   38,   26,   25,   18,
            13,   -7,   21,   16,   35,   26,   -1,  -17,
             0,   19,   41,   34,   17,   24,   21,    5 },
        // ROOK
        {  -28,  -34,  -27,  -37,  -48,  -34,  -52,  -43,
           -21,  -32,  -22,  -31,  -37,  -43,  -63,  -62,
           -17,  -20,  -14,  -13,  -22,  -17,  -32,  -53,
             4,   12,   15,    7,    9,   15,   -6,   -6,
            27,   21,   26,   20,   21,   13,   10,    0,
            20,   18,   16,   13,   10,    7,    6,   11,
            19,   23,   22,   20,   25,   32,   37,   21,
            22,   35,   45,   44,   48,   60,   50,   30 },
        // QUEEN
        { -130,  -86,  -77,  -63,  -90, -134, -192, -154,
           -48,  -62,  -30,  -28,  -23,  -71, -102,  -95,
           -44,  -10,    0,   29,   38,    6,  -30,  -46,
             9,   39,   35,   48,   64,   34,   29,   19,
             0,   40,   49,   66,   61,   63,   86,   50,
           -31,   -7,   26,   52,  102,   71,   95,    9,
           -22,   -7,   23,   53,   78,   46,   27,   -1,
            12,   -9,   30,   45,   82,   80,   13,    5 },
        // KING
        {   14,   41,   74,   63,   61,   70,   44,   10,
            81,   93,  110,  106,  105,  104,   87,   77,
            94,  115,  142,  143,  148,  139,  123,  108,
           109,  153,  177,  185,  189,  184,  162,  134,
           138,  172,  216,  218,  224,  214,  198,  145,
           115,  165,  186,  202,  216,  217,  183,  138,
           -32,   90,  150,  133,  176,  169,  149,   54,
          -158,   21,   34,   70,   82,   97,   90,  -67 }
    };
    // ---- Material imbalance (knobs) ----------------------------------------
    // Piece index 0 = the bishop pair, then pawn, knight, bishop, rook, queen.
    // imb_ours[i*(i+1)/2 + j], j <= i: our pieces i against our pieces j;
    // imb_theirs[i*(i-1)/2 + j], j < i: our pieces i against theirs j. Each
    // side's polynomial is summed, then (White's - Black's) / 16, truncated.
    int imb_ours[21] = { 1401, 40, 65, -155, 237, -101, -75, 86, 4, -37, 11, -56, 158, 216, -181, 73, 269, 118, 115, 878, 69 };
    int imb_theirs[15] = { 36, 27, 59, 171, 56, -15, -366, 66, 90, -15, 247, 154, -6, 128, 99 };

    // ---- Pawn structure (ticket 2) ------------------------------------------
    // Penalties are subtracted where they apply.
    int doubled_mg = -16;
    int doubled_eg = 58;
    int isolated_mg = 6;
    int isolated_eg = 17;
    int backward_mg = 12;
    int backward_eg = 17;
    int weak_lever_mg = -22;
    int weak_lever_eg = 68;
    int weak_unopposed_mg = 11;
    int weak_unopposed_eg = 12;
    // A blocked pawn on its fifth or sixth rank.
    int blocked_pawn_mg[2] = { -47, -1 };
    int blocked_pawn_eg[2] = { -11, -50 };
    // A connected pawn by rank, phalanx, opposition and supporters
    // (rb::connected_index). Seeded with the reference's products: the
    // middlegame value Connected[r] * (2 + phalanx - opposed) + 21 * support,
    // the endgame value that times (r - 2) / 4, truncated.
    int connected_mg[72] = { 14, 35, 56, 7, 28, 49, 22, 42, 63, 15, 35, 56, 16, 74, 147, 8, 61, 128, 41, 114, 9, 29, 83, 214, 24, 77, 129, 12, 48, 71, 44, 108, -146, 30, 77, -5, 58, 112, 194, 29, 51, 65, 67, 187, 129, 44, 86, 100, 96, 186, 125, 48, 72, -6, 233, -67, 186, -81, 117, 138, 172, 175, 214, 86, 107, 128, 53, 279, 300, 172, 193, 214 };
    int connected_eg[72] = { -3, -8, -14, -1, -7, -12, -10, -10, -15, -5, -8, -14, 0, 12, 4, 0, 10, 18, -4, 13, -59, -3, 21, -68, 6, 20, 13, 3, 6, -10, 19, 46, -59, 0, 11, 12, 29, 53, 68, 14, 16, 22, 38, 84, 64, 9, 38, 50, 72, 124, 143, 36, 50, 106, 162, 173, 139, -127, 87, 103, 172, 296, 214, 86, 107, 128, 239, 279, 300, 172, 193, 214 };

    // ---- The king's pawn shelter and storm (ticket 2; the king family) ------
    // [distance from the edge * 7 + relative rank]; rank 0 is a file without
    // a pawn, or with it behind the king.
    int shelter_strength[28] = { -43, 4, 41, 7, -20, 53, 100, -75, 85, 28, -33, -44, 62, 170, -49, 64, -16, -21, -41, 29, 112, -85, -11, -64, -80, -44, -120, -138 };
    int unblocked_storm[28] = { 116, -203, -65, 66, 74, 75, 71, 57, -192, 7, 42, 23, -3, 12, 9, -63, 98, 25, -6, 1, 10, 16, 26, 79, 76, 26, -6, -9 };
    // A storming pawn blocked by one of ours, by its relative rank.
    int blocked_storm_mg[7] = { 0, 0, 120, 9, -3, 17, 40 };
    int blocked_storm_eg[7] = { 0, 0, 59, 32, 22, 15, 7 };
    // Per step from the king to its nearest pawn.
    int king_pawn_distance_eg = 7;

    // ---- Attack maps, pieces and mobility (ticket 3) -------------------------
    // King danger's attacker weights by PieceType (knobs; the king family
    // reads their sum).
    int king_attack_weight[7] = { 0, 0, 51, 24, 10, 43, 0 };
    // Mobility by the count of attacked squares in the mobility area.
    int mob_n_mg[9] = { -51, -75, -40, -8, 2, 19, 29, 40, 51 };
    int mob_n_eg[9] = { -54, -88, -34, -10, 5, 16, 23, 25, 11 };
    int mob_b_mg[14] = { -49, -21, 18, 33, 46, 56, 63, 68, 68, 71, 85, 95, 74, 58 };
    int mob_b_eg[14] = { -15, -37, -4, 25, 42, 54, 62, 66, 70, 72, 71, 62, 69, 59 };
    int mob_r_mg[15] = { -45, -47, -1, 6, 3, 11, 19, 28, 38, 42, 42, 46, 57, 57, 78 };
    int mob_r_eg[15] = { -130, 1, 56, 78, 99, 107, 111, 120, 128, 137, 146, 151, 152, 158, 150 };
    int mob_q_mg[28] = { 132, -5, -47, -10, 22, 23, 26, 37, 50, 54, 61, 65, 68, 72, 71, 68, 73, 74, 78, 79, 68, 87, 72, 72, 94, 160, 115, 37 };
    int mob_q_eg[28] = { 121, 113, 83, 4, -52, 35, 75, 97, 100, 112, 122, 129, 137, 137, 141, 150, 150, 145, 151, 155, 158, 150, 148, 134, 131, 86, 88, 48 };
    // The piece terms; penalties are subtracted where they apply.
    int rook_on_king_ring_mg = 18;
    int rook_on_king_ring_eg = -19;
    int bishop_on_king_ring_mg = 41;
    int bishop_on_king_ring_eg = 14;
    int outpost_mg[2] = { 60, 64 };  // knight, bishop
    int outpost_eg[2] = { 25, 8 };
    int bad_outpost_mg = -9;
    int bad_outpost_eg = 19;
    int reachable_outpost_mg = 54;
    int reachable_outpost_eg = 15;
    int minor_behind_pawn_mg = 18;
    int minor_behind_pawn_eg = 17;
    int king_protector_mg[2] = { 10, 16 };  // knight, bishop; per step from our king
    int king_protector_eg[2] = { 9, 6 };
    int bishop_pawns_mg = 3;
    int bishop_pawns_eg = 7;
    int bishop_xray_pawns_mg = 13;
    int bishop_xray_pawns_eg = 3;
    int long_diagonal_bishop_mg = 66;
    int long_diagonal_bishop_eg = 26;
    int rook_on_queen_file_mg = 8;
    int rook_on_queen_file_eg = 0;
    int rook_on_file_mg[2] = { 35, 66 };  // semi-open, open
    int rook_on_file_eg[2] = { 2, 17 };
    int trapped_rook_mg = 39;
    int trapped_rook_eg = 26;
    int weak_queen_mg = 60;
    int weak_queen_eg = 12;
    int queen_infiltration_mg = 13;
    int queen_infiltration_eg = 16;

    // ---- King danger (ticket 4; knobs: the index is squared) ---------------
    // A safe check by PieceType * 2 + whether there are several.
    int safe_check[14] = { 0, 0, 0, 0, 589, 1092, 725, 443, 793, 917, 574, 861, 0, 0 };
    int kd_weak_ring = 109;        // per weak square in the king ring
    int kd_unsafe_checks = 170;    // per square an unsafe check could come from
    int kd_blockers = 2;          // per piece shielding our king from a slider
    int kd_king_attacks = 99;      // per attack on a square next to our king
    int kd_flank_attack = 31;      // times the flank attack's square, over 64
    int kd_no_queen = 1002;         // subtracted when they have no queen
    int kd_knight_defender = 227;  // subtracted when our knight defends next to our king
    int kd_shelter = 84;            // times the shelter's middlegame value, over 64, subtracted
    int kd_flank_defence = 18;      // per square we defend in our flank, subtracted
    int kd_offset = 106;
    // ---- The king's flank (ticket 4; linear) ----------------------------------
    int pawnless_flank_mg = -93;
    int pawnless_flank_eg = 117;
    int flank_attacks_mg = 7;      // per attack on our flank
    int flank_attacks_eg = -6;

    // ---- Threats (ticket 5) ---------------------------------------------------
    // By the attacked piece's PieceType: a minor attacking a weak or
    // defended piece, a rook a weak one.
    int threat_by_minor_mg[7] = { 0, 8, 69, 108, 187, 157, 509 };
    int threat_by_minor_eg[7] = { 0, 39, 59, 59, 66, 29, 439 };
    int threat_by_rook_mg[7] = { 0, 1, 67, 70, -4, 88, 515 };
    int threat_by_rook_eg[7] = { 0, 38, 46, 60, 17, 46, 625 };
    int threat_by_king_mg = 72;
    int threat_by_king_eg = 41;
    int hanging_mg = 23;
    int hanging_eg = 38;
    int weak_queen_protection_mg = 18;
    int weak_queen_protection_eg = 23;
    int restricted_piece_mg = 11;
    int restricted_piece_eg = 2;
    int threat_by_safe_pawn_mg = 180;
    int threat_by_safe_pawn_eg = 81;
    int threat_by_pawn_push_mg = 46;
    int threat_by_pawn_push_eg = 30;
    int knight_on_queen_mg = 25;
    int knight_on_queen_eg = -13;
    int slider_on_queen_mg = 40;
    int slider_on_queen_eg = 6;

    // ---- Passed pawns (ticket 5) ----------------------------------------------
    int passed_rank_mg[8] = { 0, -2, 8, 29, 58, 159, 276, 0 };
    int passed_rank_eg[8] = { 0, 49, 53, 94, 136, 185, 260, 0 };
    int passed_file_mg = 10;  // per file from the edge, subtracted
    int passed_file_eg = 11;
    // By relative rank 3 to 6 and the king's distance to the block square
    // (or to the square after it), capped at 5 (rb::passer_distance_index).
    // Seeded with the reference's truncated products, the rank weight
    // w = 5r - 13 times (d * 19 / 4), 2d and d.
    int passed_their_king_eg[24] = { 25, 7, 1, 4, 36, 66, 25, 25, 31, 80, 137, 186, -12, 15, 67, 169, 277, 314, -37, 19, 85, 299, 380, 426 };
    int passed_our_king_eg[24] = { 25, -1, -3, 5, 17, 17, 13, -8, 1, 37, 71, 97, -15, -51, 22, 87, 146, 169, -280, 39, 22, 201, 263, 264 };
    int passed_our_king_next_eg[24] = { -42, -50, 5, 23, 38, 55, -43, -80, 31, 68, 66, 63, 91, -79, -19, 67, 70, 50, 0, 17, 34, 51, 68, 85 };
    // A passer with a free block square, by relative rank 3 to 6 and the
    // path's case * 2 + whether we hold the block square
    // (rb::passer_path_index). Seeded with k * w, k = 35, 20, 9, 0, plus 5
    // when held.
    int passed_path_mg[32] = { -221, -169, -198, -140, -12, 15, -23, 11, -282, -198, -90, -35, -17, 36, -18, 35, -109, 59, 226, 320, 2, 157, -1, 71, 357, 516, 322, 537, 153, 238, 179, 181 };
    int passed_path_eg[32] = { 88, 55, 64, 48, 18, 29, -1, 9, 212, 169, 99, 120, 52, 85, 9, 40, 510, 359, 151, 234, 92, 142, 9, 74, 810, 728, 604, 905, 153, 238, 92, 339 };

    // ---- Space (ticket 5; a knob) ---------------------------------------------
    // The space count times the weight squared, times this, over 256.
    int space_weight = 14;

    // ---- Tempo, in units; converted with the value --------------------------
    int tempo = 37;
};

#define EVAL_PARAM_LIST(X)                                          \
    X(MgVal,                mg_val,                7)               \
    X(EgVal,                eg_val,                7)               \
    X(PstMgPawn,            pst_mg[0],            64)               \
    X(PstMgKnight,          pst_mg[1],            64)               \
    X(PstMgBishop,          pst_mg[2],            64)               \
    X(PstMgRook,            pst_mg[3],            64)               \
    X(PstMgQueen,           pst_mg[4],            64)               \
    X(PstMgKing,            pst_mg[5],            64)               \
    X(PstEgPawn,            pst_eg[0],            64)               \
    X(PstEgKnight,          pst_eg[1],            64)               \
    X(PstEgBishop,          pst_eg[2],            64)               \
    X(PstEgRook,            pst_eg[3],            64)               \
    X(PstEgQueen,           pst_eg[4],            64)               \
    X(PstEgKing,            pst_eg[5],            64)               \
    X(ImbOurs,              imb_ours,             21)               \
    X(ImbTheirs,            imb_theirs,           15)               \
    X(DoubledMg,            doubled_mg,            1)               \
    X(DoubledEg,            doubled_eg,            1)               \
    X(IsolatedMg,           isolated_mg,           1)               \
    X(IsolatedEg,           isolated_eg,           1)               \
    X(BackwardMg,           backward_mg,           1)               \
    X(BackwardEg,           backward_eg,           1)               \
    X(WeakLeverMg,          weak_lever_mg,         1)               \
    X(WeakLeverEg,          weak_lever_eg,         1)               \
    X(WeakUnopposedMg,      weak_unopposed_mg,     1)               \
    X(WeakUnopposedEg,      weak_unopposed_eg,     1)               \
    X(BlockedPawnMg,        blocked_pawn_mg,       2)               \
    X(BlockedPawnEg,        blocked_pawn_eg,       2)               \
    X(ConnectedMg,          connected_mg,         72)               \
    X(ConnectedEg,          connected_eg,         72)               \
    X(ShelterStrength,      shelter_strength,     28)               \
    X(UnblockedStorm,       unblocked_storm,      28)               \
    X(BlockedStormMg,       blocked_storm_mg,      7)               \
    X(BlockedStormEg,       blocked_storm_eg,      7)               \
    X(KingPawnDistanceEg,   king_pawn_distance_eg, 1)               \
    X(KingAttackWeight,     king_attack_weight,    7)               \
    X(MobNMg,               mob_n_mg,              9)               \
    X(MobNEg,               mob_n_eg,              9)               \
    X(MobBMg,               mob_b_mg,             14)               \
    X(MobBEg,               mob_b_eg,             14)               \
    X(MobRMg,               mob_r_mg,             15)               \
    X(MobREg,               mob_r_eg,             15)               \
    X(MobQMg,               mob_q_mg,             28)               \
    X(MobQEg,               mob_q_eg,             28)               \
    X(RookOnKingRingMg,     rook_on_king_ring_mg,  1)               \
    X(RookOnKingRingEg,     rook_on_king_ring_eg,  1)               \
    X(BishopOnKingRingMg,   bishop_on_king_ring_mg, 1)              \
    X(BishopOnKingRingEg,   bishop_on_king_ring_eg, 1)              \
    X(OutpostMg,            outpost_mg,            2)               \
    X(OutpostEg,            outpost_eg,            2)               \
    X(BadOutpostMg,         bad_outpost_mg,        1)               \
    X(BadOutpostEg,         bad_outpost_eg,        1)               \
    X(ReachableOutpostMg,   reachable_outpost_mg,  1)               \
    X(ReachableOutpostEg,   reachable_outpost_eg,  1)               \
    X(MinorBehindPawnMg,    minor_behind_pawn_mg,  1)               \
    X(MinorBehindPawnEg,    minor_behind_pawn_eg,  1)               \
    X(KingProtectorMg,      king_protector_mg,     2)               \
    X(KingProtectorEg,      king_protector_eg,     2)               \
    X(BishopPawnsMg,        bishop_pawns_mg,       1)               \
    X(BishopPawnsEg,        bishop_pawns_eg,       1)               \
    X(BishopXrayPawnsMg,    bishop_xray_pawns_mg,  1)               \
    X(BishopXrayPawnsEg,    bishop_xray_pawns_eg,  1)               \
    X(LongDiagonalBishopMg, long_diagonal_bishop_mg, 1)             \
    X(LongDiagonalBishopEg, long_diagonal_bishop_eg, 1)             \
    X(RookOnQueenFileMg,    rook_on_queen_file_mg, 1)               \
    X(RookOnQueenFileEg,    rook_on_queen_file_eg, 1)               \
    X(RookOnFileMg,         rook_on_file_mg,       2)               \
    X(RookOnFileEg,         rook_on_file_eg,       2)               \
    X(TrappedRookMg,        trapped_rook_mg,       1)               \
    X(TrappedRookEg,        trapped_rook_eg,       1)               \
    X(WeakQueenMg,          weak_queen_mg,         1)               \
    X(WeakQueenEg,          weak_queen_eg,         1)               \
    X(QueenInfiltrationMg,  queen_infiltration_mg, 1)               \
    X(QueenInfiltrationEg,  queen_infiltration_eg, 1)               \
    X(SafeCheck,            safe_check,           14)               \
    X(KdWeakRing,           kd_weak_ring,          1)               \
    X(KdUnsafeChecks,       kd_unsafe_checks,      1)               \
    X(KdBlockers,           kd_blockers,           1)               \
    X(KdKingAttacks,        kd_king_attacks,       1)               \
    X(KdFlankAttack,        kd_flank_attack,       1)               \
    X(KdNoQueen,            kd_no_queen,           1)               \
    X(KdKnightDefender,     kd_knight_defender,    1)               \
    X(KdShelter,            kd_shelter,            1)               \
    X(KdFlankDefence,       kd_flank_defence,      1)               \
    X(KdOffset,             kd_offset,             1)               \
    X(PawnlessFlankMg,      pawnless_flank_mg,     1)               \
    X(PawnlessFlankEg,      pawnless_flank_eg,     1)               \
    X(FlankAttacksMg,       flank_attacks_mg,      1)               \
    X(FlankAttacksEg,       flank_attacks_eg,      1)               \
    X(ThreatByMinorMg,      threat_by_minor_mg,    7)               \
    X(ThreatByMinorEg,      threat_by_minor_eg,    7)               \
    X(ThreatByRookMg,       threat_by_rook_mg,     7)               \
    X(ThreatByRookEg,       threat_by_rook_eg,     7)               \
    X(ThreatByKingMg,       threat_by_king_mg,     1)               \
    X(ThreatByKingEg,       threat_by_king_eg,     1)               \
    X(HangingMg,            hanging_mg,            1)               \
    X(HangingEg,            hanging_eg,            1)               \
    X(WeakQueenProtectionMg, weak_queen_protection_mg, 1)           \
    X(WeakQueenProtectionEg, weak_queen_protection_eg, 1)           \
    X(RestrictedPieceMg,    restricted_piece_mg,   1)               \
    X(RestrictedPieceEg,    restricted_piece_eg,   1)               \
    X(ThreatBySafePawnMg,   threat_by_safe_pawn_mg, 1)              \
    X(ThreatBySafePawnEg,   threat_by_safe_pawn_eg, 1)              \
    X(ThreatByPawnPushMg,   threat_by_pawn_push_mg, 1)              \
    X(ThreatByPawnPushEg,   threat_by_pawn_push_eg, 1)              \
    X(KnightOnQueenMg,      knight_on_queen_mg,    1)               \
    X(KnightOnQueenEg,      knight_on_queen_eg,    1)               \
    X(SliderOnQueenMg,      slider_on_queen_mg,    1)               \
    X(SliderOnQueenEg,      slider_on_queen_eg,    1)               \
    X(PassedRankMg,         passed_rank_mg,        8)               \
    X(PassedRankEg,         passed_rank_eg,        8)               \
    X(PassedFileMg,         passed_file_mg,        1)               \
    X(PassedFileEg,         passed_file_eg,        1)               \
    X(PassedTheirKingEg,    passed_their_king_eg, 24)               \
    X(PassedOurKingEg,      passed_our_king_eg,   24)               \
    X(PassedOurKingNextEg,  passed_our_king_next_eg, 24)            \
    X(PassedPathMg,         passed_path_mg,       32)               \
    X(PassedPathEg,         passed_path_eg,       32)               \
    X(SpaceWeight,          space_weight,          1)               \
    X(Tempo,                tempo,                 1)
