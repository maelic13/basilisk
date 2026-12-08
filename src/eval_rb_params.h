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
    int mg_val[7] = { 0, 139, 852, 927, 1333, 2565, 0 };
    int eg_val[7] = { 0, 234, 829, 877, 1419, 2696, 0 };

    // ---- Piece-square tables: [PieceType - 1][square], White's view --------
    // Squares a1 = 0 to h8 = 63; init_eval_tables mirrors them for Black. The
    // reference's tables are file-symmetric for the pieces; these hold all 64
    // squares, so the seed is a point of the larger space.
    int pst_mg[6][64] = {
        // PAWN
        {    0,    0,    0,    0,    0,    0,    0,    0,
           -27,  -39,  -40,  -40,   -1,  -17,  -24,  -17,
           -58,  -66,  -66,  -61,  -21,  -26,  -52,  -58,
           -19,  -46,  -39,  -21,   -5,   -4,  -41,  -20,
            35,   14,    1,   -6,   20,   37,   14,   77,
            54,  -12,  -11,   42,   57,  -66,    1,   12,
           128,   68,   37,   71,  182,  -23,    9,   53,
             0,    0,    0,    0,    0,    0,    0,    0 },
        // KNIGHT
        { -141,  -62,  -76,  -44,  -33,  -55,  -88, -159,
           -79,  -92,  -30,  -32,  -24,  -37,  -16,  -55,
           -64,  -29,   -6,  -17,   13,    5,    5,  -43,
             4,   52,   63,   46,   62,   73,   90,   24,
            45,   42,   58,  124,   69,  102,   58,   90,
           -19,   41,   89,   95,  126,  144,   49,   39,
           -45,  -21,   72,  106,  126,  141,   60,  126,
          -305, -280,   -6,    3,   -5,  -81,  -47, -281 },
        // BISHOP
        {   18,   66,  -16,  -23,  -20,  -24,   26,  -68,
            76,  -17,   39,  -26,   -6,   16,   -8,  -30,
            13,   84,   -2,   37,   11,  -23,   18,   11,
             5,    5,   64,   48,   69,   40,   22,   30,
            10,   31,   51,   94,   48,   88,   25,  -10,
            21,   40,   -7,   49,   46,   42,   49,   71,
           -45,  -40,   62,   16,   22,   17,  -85,  -11,
           -62,  -10, -119, -205, -121, -245, -123, -156 },
        // ROOK
        {  -53,  -46,  -33,  -14,   -6,  -24,   -1,  -60,
           -61,  -45,  -25,   -9,    5,   12,   35,  -48,
           -80,  -46,  -25,  -32,   -2,  -10,   37,  -14,
           -60,  -50,  -24,  -33,  -28,  -40,   40,  -55,
           -52,   -6,   -5,   24,   17,   60,   49,   21,
           -26,   10,   42,   53,  107,  104,  110,   13,
           -20,  -18,   22,   48,    4,   66,   70,   24,
           -26,   22,  -15,    3,   -4,  -50,   37,   93 },
        // QUEEN
        {   17,  -18,  -10,    0,    1,   -8,  -11,  -13,
           -19,   -3,   -6,    0,    3,   16,   36,   -7,
           -10,    8,    0,  -22,  -21,   25,   30,   26,
            -3,  -23,    2,   -8,   -2,    9,   28,   12,
           -14,   13,   -6,  -12,   -1,   15,  -16,    2,
             0,   21,   33,    8,  -36,    6,  -41,   10,
           -33,  -14,   10,    7,  -55,  -18,   18,   85,
           -89,   27,  -30,  -13, -113,    3,  133,  102 },
        // KING
        {  258,  322,  251,  208,  156,  167,  287,  262,
           309,  279,  188,  224,  197,  198,  280,  257,
           266,  318,  279,  230,  198,  213,  268,  223,
           242,  259,  126,   59,   67,   43,  129,   36,
           143,  171,   54,   13,   43,   92,   85,   70,
           153,  212,   60,   -4,   56,   48,   98,  157,
           159,  135,  114,  112,   36,   74,  132,  108,
            83,  130,   52,   -6,    3,   27,   90,   56 }
    };
    int pst_eg[6][64] = {
        // PAWN
        {    0,    0,    0,    0,    0,    0,    0,    0,
           -24,  -28,  -26,   -6,   -3,  -15,  -30,  -49,
           -24,  -31,  -31,  -22,  -20,  -15,  -29,  -40,
           -18,  -23,  -35,  -29,  -26,  -25,  -25,  -36,
            10,  -18,  -26,  -27,  -23,  -25,  -20,  -13,
            57,   39,   32,   22,   46,   48,   53,   41,
            38,   43,   61,   72,   79,   62,   51,   30,
             0,    0,    0,    0,    0,    0,    0,    0 },
        // KNIGHT
        {  -67,  -31,  -26,  -18,  -27,  -50,  -48,  -65,
           -27,    2,  -21,  -15,  -22,  -18,  -34,  -45,
           -25,   -7,   -6,   11,   19,  -17,  -25,  -31,
             6,   10,   24,   29,   45,   21,   21,    3,
            18,   16,   34,   56,   49,   41,   23,    0,
            -9,   19,   28,   39,   35,   41,   25,   -9,
           -29,    8,   20,   56,   34,    1,    4,   -7,
           -55,   18,   12,   21,   28,   13,   -9,  -61 },
        // BISHOP
        {  -41,  -26,  -14,  -14,  -15,  -22,  -45,  -67,
            -1,  -43,  -20,    3,  -14,  -18,  -62,  -63,
             3,    2,  -14,    5,   17,  -29,  -21,  -20,
            -8,    9,   14,   14,    9,    8,    5,  -34,
             9,   12,    7,   28,   31,   14,   19,  -13,
             5,   17,    1,   23,   34,   28,   27,   18,
             9,   -5,   25,   12,   37,   28,   -2,  -17,
             0,   18,   40,   32,   15,   24,   23,    5 },
        // ROOK
        {  -33,  -37,  -26,  -40,  -45,  -34,  -49,  -43,
           -26,  -32,  -23,  -36,  -40,  -40,  -63,  -65,
           -17,  -17,  -17,  -16,  -25,  -21,  -32,  -56,
             7,   11,   11,    2,    7,   16,   -7,   -9,
            26,   20,   28,   23,   19,   14,    5,   -5,
            18,   19,   13,   15,    9,    8,    1,   11,
            17,   25,   25,   17,   23,   35,   40,   21,
            17,   37,   43,   47,   51,   57,   53,   32 },
        // QUEEN
        { -132,  -85,  -76,  -65,  -89, -134, -194, -154,
           -50,  -60,  -29,  -29,  -25,  -68,  -99,  -97,
           -46,   -6,   -4,   28,   35,    2,  -28,  -47,
            13,   35,   31,   44,   63,   34,   30,   17,
             2,   41,   47,   66,   62,   66,   88,   52,
           -35,  -10,   28,   52,  100,   74,   97,    9,
           -22,   -5,   23,   55,   75,   43,   25,    1,
            12,   -7,   28,   47,   78,   80,   15,    6 },
        // KING
        {   14,   39,   70,   59,   58,   72,   47,   14,
            81,   90,  108,  106,  107,  102,   91,   79,
            90,  115,  138,  143,  148,  140,  125,  104,
           109,  155,  177,  185,  185,  182,  165,  138,
           140,  174,  212,  214,  224,  216,  194,  147,
           115,  168,  186,  201,  220,  218,  181,  137,
           -30,   91,  148,  133,  176,  171,  153,   57,
          -158,   19,   32,   69,   82,   99,   92,  -65 }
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
    int doubled_eg = 57;
    int isolated_mg = 7;
    int isolated_eg = 18;
    int backward_mg = 14;
    int backward_eg = 16;
    int weak_lever_mg = -22;
    int weak_lever_eg = 68;
    int weak_unopposed_mg = 12;
    int weak_unopposed_eg = 12;
    // A blocked pawn on its fifth or sixth rank.
    int blocked_pawn_mg[2] = { -43, -5 };
    int blocked_pawn_eg[2] = { -10, -54 };
    // A connected pawn by rank, phalanx, opposition and supporters
    // (rb::connected_index). Seeded with the reference's products: the
    // middlegame value Connected[r] * (2 + phalanx - opposed) + 21 * support,
    // the endgame value that times (r - 2) / 4, truncated.
    int connected_mg[72] = { 14, 35, 56, 7, 28, 49, 22, 42, 63, 16, 35, 56, 16, 76, 146, 8, 61, 126, 37, 117, 9, 26, 84, 210, 24, 81, 132, 12, 46, 73, 49, 108, -146, 30, 76, -7, 58, 108, 197, 29, 49, 66, 63, 190, 129, 49, 82, 100, 96, 190, 125, 48, 70, -8, 233, -67, 186, -82, 117, 138, 172, 173, 214, 86, 107, 128, 53, 279, 300, 172, 193, 214 };
    int connected_eg[72] = { -3, -8, -14, -1, -7, -12, -9, -10, -15, -3, -8, -14, 0, 9, 9, 0, 8, 16, -4, 14, -59, -4, 22, -70, 6, 16, 13, 3, 7, -12, 19, 49, -59, -2, 15, 12, 29, 56, 68, 14, 15, 22, 36, 88, 64, 11, 36, 50, 72, 124, 143, 36, 51, 106, 165, 173, 139, -127, 87, 103, 172, 295, 214, 86, 107, 128, 239, 279, 300, 172, 193, 214 };

    // ---- The king's pawn shelter and storm (ticket 2; the king family) ------
    // [distance from the edge * 7 + relative rank]; rank 0 is a file without
    // a pawn, or with it behind the king.
    int shelter_strength[28] = { -41, 8, 40, 3, -17, 52, 100, -78, 81, 32, -33, -46, 62, 172, -48, 65, -16, -19, -46, 28, 113, -86, -9, -60, -81, -43, -123, -139 };
    int unblocked_storm[28] = { 120, -204, -69, 63, 73, 79, 68, 58, -191, 9, 39, 25, -7, 13, 8, -63, 96, 25, -10, 2, 12, 19, 26, 81, 80, 22, -2, -12 };
    // A storming pawn blocked by one of ours, by its relative rank.
    int blocked_storm_mg[7] = { 0, 0, 120, 9, -7, 21, 43 };
    int blocked_storm_eg[7] = { 0, 0, 56, 34, 22, 19, 6 };
    // Per step from the king to its nearest pawn.
    int king_pawn_distance_eg = 8;

    // ---- Attack maps, pieces and mobility (ticket 3) -------------------------
    // King danger's attacker weights by PieceType (knobs; the king family
    // reads their sum).
    int king_attack_weight[7] = { 0, 0, 51, 24, 10, 43, 0 };
    // Mobility by the count of attacked squares in the mobility area.
    int mob_n_mg[9] = { -48, -80, -37, -14, 2, 18, 29, 44, 53 };
    int mob_n_eg[9] = { -54, -86, -34, -11, 4, 17, 21, 23, 15 };
    int mob_b_mg[14] = { -53, -17, 16, 31, 45, 55, 61, 64, 71, 75, 89, 95, 74, 56 };
    int mob_b_eg[14] = { -20, -35, -2, 27, 39, 53, 61, 68, 72, 74, 69, 64, 69, 57 };
    int mob_r_mg[15] = { -43, -45, -3, 3, -2, 14, 21, 28, 40, 42, 41, 49, 59, 53, 80 };
    int mob_r_eg[15] = { -128, 3, 54, 75, 99, 101, 111, 122, 130, 137, 144, 149, 154, 160, 153 };
    int mob_q_mg[28] = { 133, -5, -49, -8, 26, 20, 30, 37, 46, 54, 59, 66, 66, 69, 75, 69, 75, 78, 76, 79, 66, 89, 70, 70, 95, 161, 115, 37 };
    int mob_q_eg[28] = { 122, 111, 81, 3, -50, 35, 73, 96, 102, 109, 126, 126, 134, 139, 142, 151, 150, 146, 152, 155, 154, 154, 146, 136, 133, 86, 88, 48 };
    // The piece terms; penalties are subtracted where they apply.
    int rook_on_king_ring_mg = 19;
    int rook_on_king_ring_eg = -18;
    int bishop_on_king_ring_mg = 41;
    int bishop_on_king_ring_eg = 13;
    int outpost_mg[2] = { 64, 64 };  // knight, bishop
    int outpost_eg[2] = { 24, 7 };
    int bad_outpost_mg = -5;
    int bad_outpost_eg = 23;
    int reachable_outpost_mg = 58;
    int reachable_outpost_eg = 18;
    int minor_behind_pawn_mg = 19;
    int minor_behind_pawn_eg = 17;
    int king_protector_mg[2] = { 11, 15 };  // knight, bishop; per step from our king
    int king_protector_eg[2] = { 8, 6 };
    int bishop_pawns_mg = 3;
    int bishop_pawns_eg = 6;
    int bishop_xray_pawns_mg = 12;
    int bishop_xray_pawns_eg = 1;
    int long_diagonal_bishop_mg = 68;
    int long_diagonal_bishop_eg = 29;
    int rook_on_queen_file_mg = 12;
    int rook_on_queen_file_eg = 1;
    int rook_on_file_mg[2] = { 32, 65 };  // semi-open, open
    int rook_on_file_eg[2] = { 2, 18 };
    int trapped_rook_mg = 37;
    int trapped_rook_eg = 23;
    int weak_queen_mg = 56;
    int weak_queen_eg = 14;
    int queen_infiltration_mg = 12;
    int queen_infiltration_eg = 19;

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
    int pawnless_flank_eg = 116;
    int flank_attacks_mg = 8;      // per attack on our flank
    int flank_attacks_eg = -5;

    // ---- Threats (ticket 5) ---------------------------------------------------
    // By the attacked piece's PieceType: a minor attacking a weak or
    // defended piece, a rook a weak one.
    int threat_by_minor_mg[7] = { 0, 9, 70, 111, 191, 160, 507 };
    int threat_by_minor_eg[7] = { 0, 38, 63, 62, 70, 31, 437 };
    int threat_by_rook_mg[7] = { 0, 4, 66, 66, 0, 85, 512 };
    int threat_by_rook_eg[7] = { 0, 38, 46, 58, 19, 45, 622 };
    int threat_by_king_mg = 68;
    int threat_by_king_eg = 41;
    int hanging_mg = 20;
    int hanging_eg = 38;
    int weak_queen_protection_mg = 20;
    int weak_queen_protection_eg = 19;
    int restricted_piece_mg = 12;
    int restricted_piece_eg = 3;
    int threat_by_safe_pawn_mg = 179;
    int threat_by_safe_pawn_eg = 77;
    int threat_by_pawn_push_mg = 42;
    int threat_by_pawn_push_eg = 33;
    int knight_on_queen_mg = 27;
    int knight_on_queen_eg = -13;
    int slider_on_queen_mg = 43;
    int slider_on_queen_eg = 5;

    // ---- Passed pawns (ticket 5) ----------------------------------------------
    int passed_rank_mg[8] = { 0, 0, 7, 31, 58, 163, 276, 0 };
    int passed_rank_eg[8] = { 0, 49, 50, 96, 134, 182, 260, 0 };
    int passed_file_mg = 10;  // per file from the edge, subtracted
    int passed_file_eg = 12;
    // By relative rank 3 to 6 and the king's distance to the block square
    // (or to the square after it), capped at 5 (rb::passer_distance_index).
    // Seeded with the reference's truncated products, the rank weight
    // w = 5r - 13 times (d * 19 / 4), 2d and d.
    int passed_their_king_eg[24] = { 25, 10, 2, 3, 31, 68, 27, 22, 33, 78, 141, 184, -16, 18, 71, 170, 276, 311, -35, 15, 82, 301, 382, 427 };
    int passed_our_king_eg[24] = { 25, -4, -2, 7, 17, 16, 13, -4, -1, 36, 69, 97, -16, -54, 25, 87, 147, 170, -278, 37, 20, 204, 264, 263 };
    int passed_our_king_next_eg[24] = { -44, -50, 4, 22, 40, 57, -43, -78, 33, 65, 65, 61, 91, -80, -23, 71, 70, 51, 0, 17, 34, 51, 68, 85 };
    // A passer with a free block square, by relative rank 3 to 6 and the
    // path's case * 2 + whether we hold the block square
    // (rb::passer_path_index). Seeded with k * w, k = 35, 20, 9, 0, plus 5
    // when held.
    int passed_path_mg[32] = { -219, -168, -200, -142, -13, 18, -19, 10, -280, -197, -90, -35, -20, 37, -16, 36, -106, 61, 226, 322, 0, 160, 1, 73, 358, 518, 322, 537, 153, 238, 181, 183 };
    int passed_path_eg[32] = { 88, 53, 65, 49, 16, 30, 0, 9, 215, 170, 95, 118, 50, 87, 9, 38, 513, 361, 147, 234, 89, 140, 9, 78, 812, 729, 602, 905, 153, 238, 90, 337 };

    // ---- Space (ticket 5; a knob) ---------------------------------------------
    // The space count times the weight squared, times this, over 256.
    int space_weight = 14;

    // ---- Tempo, in units; converted with the value --------------------------
    int tempo = 36;

#ifdef BASILISK_EVAL_RELATIONAL
    // ---- The relational tables (eval_rb_relational.h) -----------------------
    // Their cells are in the order tools/texel/relational.py enumerates them.
    // Two own pawns by their files and ranks, and an own with an enemy pawn.
    int pawn_pair_own_mg[297] = { -41, -34, -25, 8, -37, 25, -4, -3, -3, 4, -44, 3, -12, -12, -8, -2, -30, -4, 1, -8, -54, 17, -13, -2, -16, -9, -46, -7, -11, -17, -1, -26, -106, 3, 68, -70, 29, 3, -25, 2, 13, 14, 10, 8, -11, -5, -10, 31, 57, 0, 33, 11, -18, -67, 48, -18, 4, -1, -10, -19, -40, 34, 0, 24, -19, -23, -84, 30, -3, -10, -21, 6, -28, -105, -21, -42, -108, -20, 3, -36, 0, 25, -57, 81, 23, 32, 0, 30, 12, 32, -15, 26, 19, 9, 8, -29, 13, -28, -14, -19, -13, -8, -11, -21, -11, 6, -21, -23, 29, 17, -3, -31, 14, -77, 24, -26, -5, -19, 9, 13, -10, 79, -5, 34, 16, 6, 5, 14, -32, 8, -15, -21, -11, 4, -20, 76, 9, -10, 7, 7, -20, 5, -27, 10, 4, -24, -20, 46, -20, 0, -50, -23, -16, 0, 60, 48, 0, 34, 1, 41, 36, 0, -90, -55, -52, -50, 2, 0, 0, -32, 24, 18, 0, 0, 23, 42, 11, 42, -5, -9, -3, 4, -24, -30, -66, -10, -41, -6, 1, -40, 11, -12, 25, 1, -21, 7, 0, 1, -11, -70, -33, -31, -19, 15, 5, 4, -3, -26, -16, -26, 25, 8, 15, -6, -5, -53, 6, -5, 13, 26, -28, 8, 57, 0, 15, -14, 5, 29, 40, 61, 11, 16, 24, 11, 64, 51, 0, 0, -36, -46, 27, 21, 44, 7, -8, 13, 34, 41, 0, 0, -116, -108, 30, 42, 0, 0, -26, 3, 33, 0, 0, -21, 16, -13, 0, 0, 85, 8, 11, -21, -78, 0, -23, -2, -47, -91, 1, -6, -26, -84, -72, -48, -54, -92, 20, 6, -28, -65, -31, 0, 42, 25, -33, 0, 25, 40, 0 };
    int pawn_pair_own_eg[297] = { -26, -78, -85, -53, -34, -12, -12, -9, -19, -45, -33, -6, 2, -9, -18, -9, -24, -30, -77, -46, -46, -6, -10, -9, -5, -14, -21, 9, -10, -13, -5, -5, -35, -74, -64, -15, -5, -11, -7, -6, 17, -29, 5, -1, -16, -16, -3, -22, -63, 0, -16, -12, -22, -20, -32, 94, -1, -4, -8, -28, 21, 0, 0, -18, -16, 23, -50, -27, -17, 14, -12, -12, -1, 40, 91, -14, -25, 14, 103, 28, 0, 11, 20, -39, 10, 94, 0, -12, -28, -30, -1, -25, -8, -1, -11, -12, -54, -47, -70, 3, 2, -16, -23, -24, -14, -19, -19, -34, -1, -1, -14, -19, -26, -50, 8, -10, -5, -3, -17, -40, -35, -6, -5, 3, 2, -3, -14, 15, -11, 10, 8, -14, -5, -21, -21, -16, 30, -8, -21, -9, -2, 3, 104, -16, 9, -5, -19, 22, 14, 0, -1, -22, 29, 5, 29, -39, 0, -10, -10, -9, 72, 0, 14, -17, -21, 94, 17, 0, 0, -9, 23, 2, 0, 0, 0, -42, -23, -5, 24, -2, 6, -7, -13, -36, -36, -1, 6, -2, -15, -33, -37, -9, -40, -19, 27, -14, -2, -4, -8, -55, -86, -6, -19, -14, -3, -23, -21, -7, 5, 13, 0, 11, -7, -3, 18, -7, 9, -1, -29, -8, -3, -10, 18, 0, 1, -4, -7, -3, 12, 105, -5, -4, -10, -29, 12, 12, 0, 0, -19, 22, 23, 64, 15, -54, -24, -10, 15, 73, 0, 0, -38, -18, 39, 28, 0, 0, -25, -23, 6, 0, 0, 11, -37, -16, 0, 0, 20, 36, -11, -17, -54, 0, -14, -14, -16, 2, -1, 1, -9, -31, -71, 10, -10, 7, -5, -8, 5, -58, 22, 0, -13, 15, 64, 0, -47, 53, 0 };
    int pawn_pair_enemy_mg[279] = { -36, 21, 28, 0, 92, 54, 15, 7, -17, 2, 10, 21, 6, -9, -4, 6, 0, 14, 34, 19, 73, 23, 6, 5, 5, -5, 39, 8, -16, -5, 6, 0, 0, 19, 31, 37, 63, 10, 19, -50, 14, -4, -9, 4, 2, 0, 0, 29, -28, -10, -28, 41, 30, -29, -12, -23, -7, -13, 7, 0, 0, -30, -25, -78, -15, 35, -2, -38, -56, -36, -21, 30, 0, 0, -21, -97, -79, -149, 0, 3, -73, 2, 4, 30, -27, -21, -5, -14, 76, 46, -7, -3, -5, -13, 53, -25, -2, 3, -8, -12, 0, -25, 4, -41, 15, 8, 15, -9, -14, 26, -5, 5, -5, -8, -24, 0, 15, 27, 12, -5, 50, 6, 4, -61, -19, 20, 2, -6, 4, 0, 33, -24, 16, -2, -7, 48, 13, 5, -42, -3, 16, 0, -30, 0, 0, 1, -54, -42, 6, 46, 0, -62, -35, 7, 15, -25, 0, 0, 2, -42, -47, -64, 0, 4, 44, 28, 20, 0, -19, 16, 13, 9, 56, -3, -31, -14, -22, -5, 24, -39, -12, -21, -22, -5, 0, 8, 16, 33, 19, -30, 9, -22, -14, 71, -22, -21, -6, 1, 16, 0, -26, 22, 6, 1, 34, -5, 47, 4, -27, 6, -12, 4, 31, 0, 45, 54, 34, 1, 5, 63, 7, 19, -27, -3, 9, 26, 4, 0, 0, 36, 25, 30, 0, 0, -72, 4, 17, 32, 8, 52, 0, 0, -53, 35, -5, 0, 0, 0, 95, -2, -50, 0, -47, 1, -16, -7, 0, 0, -45, -30, -17, 0, 26, 24, 83, 51, -14, 10, 0, 63, 41, 41, -15, 37, 93, 21, 12, 0, 0 };
    int pawn_pair_enemy_eg[279] = { -19, -1, 4, -6, 53, 52, -6, -6, -3, -1, -37, 2, -3, -4, 3, -7, 0, 6, 11, 15, 5, 28, 7, -3, 2, -31, 1, 0, -4, -1, -6, 0, 0, -17, 15, 8, 19, 1, 4, -58, 1, -9, 0, -1, -8, 0, 0, -8, 32, 7, 4, 9, 17, -18, -9, -2, -3, 7, -7, 0, 0, 23, 16, 18, 21, 36, 34, -1, 9, 19, 17, -4, 0, 0, 43, 25, 25, -79, 0, -12, 17, 37, 35, 10, -17, 0, 2, 1, -13, 38, -4, -1, -3, -2, -22, 12, 4, 2, 7, -12, 0, 1, 7, 18, 2, -3, -3, 0, -4, -35, -1, 0, 6, 6, 1, 0, -27, -27, 10, -6, -17, -12, -6, -80, -37, 0, 2, -4, -8, 0, 20, -13, -3, 15, -4, -8, -12, -46, -30, -9, 3, 5, -5, 0, 0, -2, 2, -6, 21, 8, 0, -36, 17, 15, 16, -17, 0, 0, 7, 14, 3, -37, 0, -46, 32, 39, 55, 0, 29, -1, -7, -2, -18, 0, 10, 2, 7, 8, -10, 12, 3, -5, 4, 9, 0, -4, -4, 2, 3, 7, -1, 6, 10, -27, 0, 0, 4, -6, 2, 0, -8, -35, 0, 2, 4, 6, 11, -31, -32, -3, -1, 3, 6, 0, -27, -20, -35, -1, 1, 13, -2, -35, -36, -4, -5, 0, -8, 0, 0, -21, -20, -14, 6, 0, 13, -11, 16, 26, 1, -26, 0, 0, 15, -13, -10, 0, 0, 0, 15, 60, 40, 0, 25, 3, 1, 4, 0, 0, -14, -5, -13, 0, -2, 5, -5, 14, -3, 0, 0, -52, -5, -12, -6, -76, -38, -20, -11, 0, 0 };
    // A passer's relative rank, 3 to 6, and who stands on its block square.
    int passer_blocker_mg[24] = { -3, -5, 34, -5, -29, -14, -27, 1, 59, -11, -60, -22, 26, 9, 35, 37, -46, 66, 23, 100, 5, 222, 116, 120 };
    int passer_blocker_eg[24] = { -33, -5, 25, 25, 0, -4, -24, -23, 31, 53, 0, 12, -7, -37, 15, 121, 0, 9, 1, -93, 28, 373, 0, 12 };
    // On a board without a queen: added to a knight's, a bishop's and a rook's
    // mobility, and to the squares of pawns (a2 to h7), knights, bishops,
    // rooks and kings.
    int mob_queenless_mg[38] = { -72, -7, -17, -17, -7, 0, 7, 9, 16, -37, -13, -10, -10, -15, -10, 4, -4, 10, 7, 10, 46, 3, 74, -74, 50, 53, 30, 30, -4, -4, -9, -8, -13, -11, 2, 1, 10, 24 };
    int mob_queenless_eg[38] = { -7, 1, 7, 9, 3, 1, -2, -3, -10, -1, 7, 12, 4, 8, 3, -1, -2, -5, -5, -4, -7, -5, -10, -255, -2, -2, 3, -6, 8, 4, 4, 1, 2, 1, -2, -6, -5, -7 };
    int pst_queenless_mg[304] = { -28, 12, 26, 67, 51, -2, -45, -49, -23, 20, 53, 30, 47, 48, -28, -57, -28, 17, 14, 55, 43, 32, 22, -38, -12, 12, 52, 64, 47, 46, 28, -33, -47, -40, -17, 12, 11, 44, 44, -9, -23, 18, -90, 9, 18, 36, 26, -20, -31, 58, 32, 8, 39, 14, 5, -38, 16, 36, 17, 26, 12, -3, -29, 7, 116, 55, 32, 24, 31, 24, 3, 24, 117, 68, 60, 63, 66, 20, 51, 19, 95, 121, 61, 92, 51, 11, 20, 27, 121, 123, 42, 28, 24, -9, 34, 11, 92, 96, 55, 103, 7, 71, 29, -25, 0, 62, 72, 63, 61, 16, -2, 0, 23, -20, -9, 15, 41, 29, -1, -19, 28, -11, -16, 10, 25, 10, 20, -1, 26, 28, 18, -10, 9, 51, -7, -3, 50, 52, 15, -28, 14, -29, 65, -68, 22, 33, 33, 42, -36, 17, -12, 62, 45, -8, 12, 19, 67, 15, 20, 8, 61, -6, 12, 26, 13, 63, 40, -2, 5, -37, 43, 66, 34, 52, 46, -1, 99, 90, 86, 55, 70, 72, 15, 65, 97, 97, 57, 55, 39, 28, 49, 4, 81, 44, 56, 53, 15, 22, -4, 28, 72, 40, 45, 24, -1, 2, -4, 55, 99, 64, 51, -2, -24, -38, -36, 16, 71, 83, 45, 12, -19, -32, 16, 54, 134, 125, 65, 54, 33, 78, 121, 136, 103, 29, 54, 45, 22, 110, 34, 35, -97, -44, -9, -19, -59, -14, -49, -44, -77, -34, 2, -9, 15, -16, -66, -72, -3, 37, 38, 12, 15, 55, 26, -2, 12, 42, 53, 83, 156, 141, 133, 22, 3, 1, 28, 22, 28, 66, 65, -1, 7, 20, 13, 14, 15, 33, 38, 2, 1, 16, 7, 2, 10, 9, -4, 2, 1, 2, -3, 1, -1, 3, 0, -2 };
    int pst_queenless_eg[304] = { 20, 8, -11, -31, -22, -14, 10, 29, 4, 9, 3, -5, 1, 1, 8, 9, 16, 17, 14, 10, 16, 13, 16, 16, 10, 17, 10, 4, 16, 19, 19, 15, 2, 7, 2, 2, -3, 9, -8, -6, -14, -16, -22, -27, -19, -16, -12, -14, -7, -18, -2, 3, -2, -2, 0, 26, -2, -3, -3, 1, 1, -4, -2, -4, -16, -7, -1, -3, -10, 0, -2, 2, -14, -8, -13, -13, -18, -10, -19, -16, -16, -18, -9, -25, -19, -12, -17, -9, -16, -21, -3, -2, -13, -11, -19, -24, -5, -12, -5, -23, -9, -16, -5, -16, -30, -21, -12, -18, -5, -12, -5, 0, -14, -4, -6, -13, -15, -19, -11, 3, -13, -3, -1, -16, -8, -14, -12, 5, -15, -10, -17, -8, -13, -13, -6, -12, -15, -14, -10, -1, -8, 0, -22, 14, -14, -9, -8, -16, -7, -9, -16, -12, -12, -1, -8, -13, -11, -16, -13, -16, -15, -7, -15, 0, -9, -11, -8, -8, -12, -6, -10, -9, -7, -10, -18, -12, -18, -9, -13, -6, -12, -17, -3, -14, -9, -13, -7, -9, -5, -8, -1, 2, -8, -7, -5, -10, -4, -5, -4, 3, -13, -9, -8, -8, -8, -15, -5, -13, -16, -12, -14, -14, -8, -8, -1, -1, -10, -16, -11, -10, -7, -9, -5, -16, -19, -20, -17, -12, -11, -22, -23, -21, -9, -12, -9, -17, -16, -15, -21, -12, 10, 0, 1, 10, 13, 2, 2, 6, -6, -2, 2, 3, 2, 3, 2, -3, 6, -3, 3, 2, 1, -2, -2, 6, -6, -6, -2, -3, 2, -2, -8, -6, -11, -9, 3, 1, -2, -4, -2, -10, -15, -15, -6, -3, -10, -6, -8, -11, -20, -13, -2, -6, -6, -10, -22, -23, 10, 27, 17, 0, -15, -25, -31, -57 };
#endif
};

// The relational tables' slots, after every other: EVAL_PARAM_LIST ends with
// this list, which is empty without the tables.
#ifdef BASILISK_EVAL_RELATIONAL
#define EVAL_RELATIONAL_LIST(X)                                     \
    X(PawnPairOwnMg,        pawn_pair_own_mg,    297)               \
    X(PawnPairOwnEg,        pawn_pair_own_eg,    297)               \
    X(PawnPairEnemyMg,      pawn_pair_enemy_mg,  279)               \
    X(PawnPairEnemyEg,      pawn_pair_enemy_eg,  279)               \
    X(PasserBlockerMg,      passer_blocker_mg,    24)               \
    X(PasserBlockerEg,      passer_blocker_eg,    24)               \
    X(MobQueenlessMg,       mob_queenless_mg,     38)               \
    X(MobQueenlessEg,       mob_queenless_eg,     38)               \
    X(PstQueenlessMg,       pst_queenless_mg,    304)               \
    X(PstQueenlessEg,       pst_queenless_eg,    304)
#else
#define EVAL_RELATIONAL_LIST(X)
#endif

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
    X(Tempo,                tempo,                 1)               \
    EVAL_RELATIONAL_LIST(X)
