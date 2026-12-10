#include "eval.h"
#include "attacks.h"
#include <algorithm>
#include <array>
#include <climits>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <mutex>
#include <utility>
#ifdef BASILISK_TUNE
#include <cctype>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
#endif
#include "board_trace.h"

// The evaluator is this one translation unit; its families live in the
// headers below, which nothing else includes. The order of the sum and
// its three reads are evaluate_full()'s, at the end of this file.
#include "eval_common.h"
#include "eval_endgame.h"
// The evaluation's families in the classical form, composed with the
// endgame layer above.
#include "eval_rb.h"

#ifdef TEXEL_TRACE
// Reconstruction: linear tapered score from trace counts and weights.
int reconstruct(const EvalTrace& tr, const EvalParams& w) {
    int mg_dot = 0, eg_dot = 0;
#define X(name, member, len) \
    { const auto weights = eval_param_cspan(w.member, (len)); \
      int base = eval_param_offset(EPG_##name); \
      for (size_t i = 0; i < weights.size(); i++) { \
          mg_dot += tr.mg[base + int(i)] * weights[i]; \
          eg_dot += tr.eg[base + int(i)] * weights[i]; \
      } }
    EVAL_PARAM_LIST(X)
#undef X
    return (mg_dot * tr.phase + eg_dot * (24 - tr.phase)) / 24;
}
#endif // TEXEL_TRACE

// Global evaluation parameters (defaults in EvalParams.h).
// Call init_eval_tables(g_eval_params) again after changing these.
EvalParams g_eval_params;

#ifdef BASILISK_ABLATION
uint32_t g_eval_ablation_mask = 0;

void set_eval_ablation_mask(uint32_t mask) {
    g_eval_ablation_mask = mask & ((1u << EVAL_ABLATION_BITS) - 1);
}

uint32_t eval_ablation_mask() { return g_eval_ablation_mask; }
#endif

// Lazy-eval margin (Step 3.11): if the cheap (material/PST/imbalance/pawns/minor)
// tapered score exceeds this, the expensive positional block is skipped. Tuned
// under a lazy-on-vs-off SPRT; conservative start.

// g_eval_tables_generation (psq_table.h, defined with the board) counts
// init_eval_tables() calls: the parameters a cached value was computed on.

void init_eval_tables(const EvalParams& p) {
    ++g_eval_tables_generation;
    // Build the KPK bitbase at start-up, not on its first probe: that probe
    // runs inside whichever search first reaches KPK, late in a game, and the
    // ~10 ms build was charged to that move's clock. call_once keeps the probe
    // path safe for callers that never ran this.
    std::call_once(g_kpk_once, kpk_init);

    for (int pt = PAWN; pt <= KING; pt++) {
        for (int sq = 0; sq < 64; sq++) {
            PIECE_SQUARE[make_piece(WHITE, PieceType(pt))][sq] = {
                p.mg_val[pt] + p.pst_mg[pt - 1][sq], p.eg_val[pt] + p.pst_eg[pt - 1][sq]};
            // Black: mirror rank
            int msq = sq ^ 56;
            PIECE_SQUARE[make_piece(BLACK, PieceType(pt))][sq] = {
                -(p.mg_val[pt] + p.pst_mg[pt - 1][msq]), -(p.eg_val[pt] + p.pst_eg[pt - 1][msq])};
        }
    }
#ifdef BASILISK_EVAL_RELATIONAL
    rb::init_relational_tables(p);
#endif
}

Evaluator::Evaluator() {
    clear_pawn_table();
}

void Evaluator::clear_pawn_table() {
    std::memset(pawn_table_->entries, 0, sizeof(pawn_table_->entries));
    std::memset(imbalance_table_, 0, sizeof(imbalance_table_));
    imbalance_generation_ = g_eval_tables_generation;
}

// ---- Main evaluation -------------------------------------------------------

int Evaluator::evaluate_undamped(const Board& b) {
    bool verdict = false;
    return evaluate_full(b, verdict, false);
}

bool Evaluator::draw_verdict(const Board& b) {
    bool verdict = false;
    evaluate_full(b, verdict, true);
    return verdict;
}

// A verdict query evaluates a node the search has already counted, so it
// adds nothing to the endgame census or the lazy audit; eval_calls counts it,
// since it pays for an evaluation.
int Evaluator::evaluate_full(const Board& b, bool& verdict, [[maybe_unused]] bool query) {
#ifdef BASILISK_BOARD_TRACE
    board_trace::EvalScope trace_eval_scope;
#endif
    DIAG_COUNT(++eval_calls);
#ifdef BASILISK_TUNE
    if (diag_endgames && !query)
        record_endgame_occurrence(b, endgame_occurrence);
#endif
    rb::Evaluation<false> e(b, pawn_table_->entries, imbalance_table_, imbalance_generation_,
                            g_eval_tables_generation,
                            {rebuild_clamps, pawn_probes, pawn_hits, queenless_evals, passers_seen}, nullptr);
    const int served = e.value(verdict);
#if !defined(TEXEL_TRACE) && (defined(BASILISK_TUNE) || defined(BASILISK_DIAGNOSTIC))
    if (diag_lazy && !query && e.exit_taken()) {
        // The lazy audit: the whole function evaluated on the side, its counters
        // kept out of the search's, and the exit's value served either way, so
        // the audit is bench-identical. The caches it reads hold functions of
        // their keys, so what it stores changes no later value.
        int64_t clamps = 0, probes = 0, hits = 0, queenless = 0, passers = 0;
        bool full_verdict = false;
        rb::Evaluation<false, false> full(b, pawn_table_->entries, imbalance_table_, imbalance_generation_,
                                          g_eval_tables_generation,
                                          {clamps, probes, hits, queenless, passers}, nullptr);
        const int full_served = full.value(full_verdict);
        const int threshold = e.exit_taken() == 1 ? EVS(lazy_threshold_1) : EVS(lazy_threshold_2);
        const int64_t d = std::llabs((long long)full_served - served);
        const bool flip = (full_served > 0) != (served > 0) && full_served != 0 && served != 0;
        const bool crossing = !rb::lazy_skip(full.sum(), threshold, full.npm());
        LazyExitAudit& a = lazy_exit_audit[e.exit_taken() - 1];
        a.fires++;
        a.absdelta_sum += d;
        a.absdelta_max = std::max<int64_t>(a.absdelta_max, d);
        a.sign_flips += flip;
        a.crossings += crossing;
        lazy_fires++;
        lazy_absdelta_sum += d;
        lazy_absdelta_max = std::max<int64_t>(lazy_absdelta_max, d);
        lazy_sign_flips += flip;
        lazy_margin_crossings += crossing;
    }
#endif
    return served;
}

int Evaluator::rebuild_record(const Board& b, EvalRebuildRecord& out) {
    out = EvalRebuildRecord{};
    bool verdict = false;
    return rb::Evaluation<true>(b, pawn_table_->entries, imbalance_table_, imbalance_generation_,
                                g_eval_tables_generation,
                                {rebuild_clamps, pawn_probes, pawn_hits, queenless_evals, passers_seen},
                                &out).value(verdict);
}

const char* Evaluator::material_entry_mismatch(const Board& b) {
    using namespace rb;
    const ImbalanceEntry& me = material_entry(b, imbalance_table_, imbalance_generation_,
                                              g_eval_tables_generation);
    int counts[NCOLORS][6];
    for (int c = 0; c < NCOLORS; c++) {
        counts[c][0] = count(b, Color(c), BISHOP) > 1;
        for (int pt = PAWN; pt <= QUEEN; pt++)
            counts[c][pt] = count(b, Color(c), PieceType(pt));
    }
    const EvalParams& p = g_eval_params;
    if (me.value != (imbalance_polynomial(counts[WHITE], counts[BLACK], p)
                   - imbalance_polynomial(counts[BLACK], counts[WHITE], p)) / 16)
        return "value";
    if (me.npm != non_pawn_material(b))
        return "npm";
    if (me.phase != game_phase(b))
        return "phase";
    if (me.piece_phase != piece_count_phase(b))
        return "piece_phase";
    for (int c = 0; c < NCOLORS; c++)
        if (me.pawns[c] != count(b, Color(c), PAWN))
            return "pawns";
    const int queens = popcount(pieces(b, QUEEN));
    if (queens == 1) {
        const Color minors = count(b, WHITE, QUEEN) == 1 ? BLACK : WHITE;
        if (me.queen_sf != (EVS(sf_queen_base)
                            + EVS(sf_queen_minor) * (count(b, minors, BISHOP) + count(b, minors, KNIGHT))) / 8)
            return "queen_sf";
    } else if (me.queen_sf != -1) {
        return "queen_sf";
    }
    if (me.one_bishop_each != (count(b, WHITE, BISHOP) == 1 && count(b, BLACK, BISHOP) == 1))
        return "one_bishop_each";
    if (!me.one_bishop_each && is_opposite_coloured_bishops(b))
        return "one_bishop_each";
    if (me.bishop_each_only != (non_pawn_material(b, WHITE) == NPM_BISHOP
                                && non_pawn_material(b, BLACK) == NPM_BISHOP))
        return "bishop_each_only";
    if (me.rook_each_only != (non_pawn_material(b, WHITE) == NPM_ROOK
                              && non_pawn_material(b, BLACK) == NPM_ROOK))
        return "rook_each_only";
    const bool silent = counts[WHITE][PAWN] && counts[BLACK][PAWN]
                     && (pieces(b, KNIGHT) | pieces(b, BISHOP) | pieces(b, QUEEN));
    if (me.layer_silent != silent)
        return "layer_silent";
    if (me.layer_silent) {
        static constexpr int scores[] = {-30000, -2000, -201, -200, -1, 0, 1, 200, 201, 2000, 30000};
        for (const int s : scores) {
            bool verdict = false;
            int kind = -1;
            if (endgame_layer<false, false>(b, s, verdict, kind) != s || kind != LAYER_SILENT || verdict)
                return "layer_silent: the layer acted";
            for (int phase24 = 0; phase24 <= TOTAL_PHASE; phase24++)
                if (mate_drive_eg(b, s, phase24) != 0)
                    return "layer_silent: the drive acted";
        }
    }
    return nullptr;
}

// ---- Tune-only: eval file loader and dumper --------------------------------
#ifdef BASILISK_TUNE

// Write current g_eval_params to stdout in "name index value" format, after
// the vector schema's line. This defines the canonical round-trip format
// consumed by load_eval_params.
void run_dumpeval() {
    const EvalParams& p = g_eval_params;
    std::cout << "# basilisk-texel-vector-v2\n";
#define X(name, member, len) \
    { const auto values = eval_param_cspan(p.member, (len)); \
      for (size_t i = 0; i < values.size(); i++) \
          std::cout << #name << " " << i << " " << values[i] << "\n"; }
    EVAL_PARAM_LIST(X)
#undef X
    std::cout.flush();
}

// Load "name index value" lines from filename into p, then rebuild eval tables.
// Unknown names are a hard error; indices out of range are a hard error.
static void load_eval_params(const char* filename, EvalParams& p) {
    // A span rather than a {pointer, length} pair: the length travels with the
    // data, so the range check below cannot consult the wrong one.
    std::unordered_map<std::string, std::span<int>> table;
#define X(name, member, len) \
    table[#name] = eval_param_span(p.member, (len));
    EVAL_PARAM_LIST(X)
#undef X

    std::ifstream f(filename);
    if (!f)
        throw std::runtime_error(std::string("Cannot open eval file: ") + filename);

    std::string line;
    int lineno = 0;
    bool schema = false;
    while (std::getline(f, line)) {
        ++lineno;
        if (!line.empty() && line.back() == '\r')
            line.pop_back();
        // v1 held KdFlankAttack and KdShelter in eighths; read as v2 each
        // would apply an eighth of itself.
        if (line == "# basilisk-texel-vector-v1")
            throw std::runtime_error(std::string("A v1 eval file (") + filename
                                     + "): KdFlankAttack and KdShelter are in eighths there; "
                                       "multiply both by 8 and write the v2 schema line");
        if (line == "# basilisk-texel-vector-v2")
            schema = true;
        if (line.empty() || line[0] == '#') continue;
        std::istringstream ss(line);
        std::string name;
        int idx, val;
        if (!(ss >> name >> idx >> val))
            throw std::runtime_error("Bad format at line " + std::to_string(lineno)
                                     + ": '" + line + "'");
        auto it = table.find(name);
        if (it == table.end())
            throw std::runtime_error("Unknown eval param '" + name
                                     + "' at line " + std::to_string(lineno));
        const std::span<int> slot = it->second;
        if (idx < 0 || size_t(idx) >= slot.size())
            throw std::runtime_error("Index " + std::to_string(idx)
                                     + " out of range for '" + name
                                     + "' (length " + std::to_string(slot.size())
                                     + ") at line " + std::to_string(lineno));
        slot[size_t(idx)] = val;
    }
    if (!schema)
        throw std::runtime_error(std::string("No `# basilisk-texel-vector-v2` line in ") + filename);
}

// Called at engine startup. If BASILISK_EVAL_FILE is set, loads it and
// rebuilds the MG/EG tables. Pawn caches are always fresh at startup.
void load_eval_file_if_set() {
    const char* path = std::getenv("BASILISK_EVAL_FILE");
    if (!path || path[0] == '\0') return;
    load_eval_params(path, g_eval_params);
    init_eval_tables(g_eval_params);
}

// ---- Tune-only: the evaluation's structure coordinates and knobs as options ----
// The table is src/eval_structure.h.
EvalStructure g_eval_structure;
uint32_t g_eval_tune_serial = 0;

namespace {

std::string lowered(const char* s) {
    std::string out(s);
    for (char& c : out)
        c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
    return out;
}

// What a cached evaluation computed with an old value is cleared: the
// material entries and the boards' piece-square sums by the tables'
// generation, the pawn entries by the serial in their key.
void eval_tune_changed() {
    ++g_eval_tune_serial;
    init_eval_tables(g_eval_params);
}

} // namespace

std::vector<EvalTuneOption> eval_tune_options() {
    std::vector<EvalTuneOption> out;
#define BASILISK_EVS_OPT(field, uci, seed, lo, hi) out.push_back({#uci, seed, lo, hi});
    BASILISK_EVAL_STRUCTURE(BASILISK_EVS_OPT)
    const EvalParams compiled;
#define BASILISK_KA_OPT(uci, field, idx, lo, hi) out.push_back({#uci, compiled.field[idx], lo, hi});
#define BASILISK_KS_OPT(uci, field, lo, hi) out.push_back({#uci, compiled.field, lo, hi});
    BASILISK_EVAL_KNOBS(BASILISK_KA_OPT, BASILISK_KS_OPT)
#undef BASILISK_KA_OPT
    BASILISK_EVAL_JOINT(BASILISK_EVS_OPT, BASILISK_KS_OPT)
#undef BASILISK_KS_OPT
#undef BASILISK_EVS_OPT
    return out;
}

std::string eval_tune_option_lines() {
    std::string out;
    for (const EvalTuneOption& o : eval_tune_options())
        out += "option name " + o.name + " type spin default " + std::to_string(o.seed)
             + " min " + std::to_string(o.min) + " max " + std::to_string(o.max) + "\n";
    return out;
}

bool set_eval_tune_option(const std::string& name_lower, int value) {
#define BASILISK_EVS_SET(field, uci, seed, lo, hi)                                   \
    if (name_lower == lowered(#uci)) {                                                \
        g_eval_structure.field = std::clamp(value, lo, hi);                           \
        eval_tune_changed();                                                          \
        return true;                                                                  \
    }
    BASILISK_EVAL_STRUCTURE(BASILISK_EVS_SET)
#define BASILISK_KA_SET(uci, field, idx, lo, hi)                                     \
    if (name_lower == lowered(#uci)) {                                                \
        g_eval_params.field[idx] = std::clamp(value, lo, hi);                         \
        eval_tune_changed();                                                          \
        return true;                                                                  \
    }
#define BASILISK_KS_SET(uci, field, lo, hi)                                          \
    if (name_lower == lowered(#uci)) {                                                \
        g_eval_params.field = std::clamp(value, lo, hi);                              \
        eval_tune_changed();                                                          \
        return true;                                                                  \
    }
    BASILISK_EVAL_KNOBS(BASILISK_KA_SET, BASILISK_KS_SET)
    BASILISK_EVAL_JOINT(BASILISK_EVS_SET, BASILISK_KS_SET)
#undef BASILISK_KA_SET
#undef BASILISK_KS_SET
#undef BASILISK_EVS_SET
    return false;
}

#endif // BASILISK_TUNE
