#!/usr/bin/env python3
"""Read PGN move comments under cyclic (movestogo) time controls.

Two writers' PGNs are read, the form decided game by game from its move
comments, so a file may hold both and a resumed run's games each read right:

- fastchess: `<score>/<depth> <elapsed>s` with optional `tl=` (time left) and
  `latency=`, under a `TimeControl` such as `40/10` (cute-chess stages and
  `m:ss` accepted, the first stage read);
- Colosseum 0.6.0 on: `{s= d= t=<ms>ms h=<ms>ms n= c=<ms>ms}`, where `c=` is
  the mover's clock after the move (increment and, at a period's end, the next
  period's time included) and `h=` the harness overhead, read where fastchess
  gives latency; the control is `TimeControl` (`40/10`, `40/10+0.1`) or the
  `WhiteTimeControl`/`BlackTimeControl` pair when the sides differ. Without
  `c=` the clock is rebuilt from `t=`; a `c=` more than a millisecond from the
  clock rebuilt from the previous one is listed in `clock_disagreements`.

Headers `Termination` and `Result` are read too; no engine runs. Reports
per-engine and combined summaries of:

- time losses: `[Termination "time forfeit"]` (both writers; the loser is
  the side the `Result` scores against), fastchess's `loses on time` move
  comments and Colosseum's `{forfeit ...}` comment, which follows the last move
  played; cross-checked against any companion fastchess console log;
- the clock left at each period's last move (`movestogo == 1`, pre-refill):
  median, minimum, 5th percentile, and counts under 20 ms / 50 ms;
- the share of moves past three shares (`spent > 3 * clock_before / mtg`,
  reported over all positive-clock moves and over `mtg >= 4` eligible moves,
  alongside the nominal `3 * period_ms / period_moves` cross-check);
- the latency (fastchess `latency=`, Colosseum `h=`).

Each move's side is taken strictly from the chess board (`board.turn`), never
from ply parity, because UHO openings frequently start with Black to move.

Usage:
  python tools/diag/cyclic_clock_read.py <run-dir | games.pgn> [...] [--tc TC] [--log FILE] [--json OUT]
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import pathlib
import re
import statistics
import sys

try:
    import chess
    import chess.pgn
except ImportError:  # pragma: no cover
    sys.exit("python-chess is required: pip install chess")

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from replay_games import C_TOLERANCE_MS, FORFEIT, game_control, move_fields  # noqa: E402


class Refused(Exception):
    pass


STAGE_SPLIT_RE = re.compile(r":(?=\d+/)")
CYCLIC_STAGE_RE = re.compile(
    r"^(?P<moves>\d+)/(?P<time>(?:\d+:)?\d+(?::\d+)?(?:\.\d+)?)(?:\+(?P<inc>\d+(?:\.\d+)?))?$"
)
SCORE_TIME_RE = re.compile(
    r"(?:^|[\s,{])(?P<score>[+-]?(?:\d+(?:\.\d+)?|M-?\d+|#-?\d+|M#|inf|nan))/(?P<depth>\d+)\s+(?P<sec>\d+(?:\.\d+)?)s\b"
)
TL_RE = re.compile(
    r"\btl=(?P<val>-?(?:\d+:\d{2}:\d{2}(?:\.\d+)?|\d+(?:\.\d+)?))(?P<unit>ms|s)?\b"
)
LATENCY_RE = re.compile(
    r"\blatency=(?P<val>-?\d+(?:\.\d+)?)(?P<unit>ms|s)?\b"
)
BOOK_RE = re.compile(r"^\s*book\s*$", re.IGNORECASE)
TIME_FORFEIT_COMMENT_RE = re.compile(
    r"\b(?:(?P<color>White|Black)\s+)?(?:loses|forfeits)\s+on\s+time\b", re.IGNORECASE
)
OTHER_FAULT_COMMENT_RE = re.compile(
    r"\b(?:disconnects?|stalls?|illegal\s+move)\b", re.IGNORECASE
)
LOG_TIMEOUTS_RE = re.compile(r"\bTimeouts:\s*(\d+)\b", re.IGNORECASE)
LOG_CRASHED_RE = re.compile(r"\bCrashed:\s*(\d+)\b", re.IGNORECASE)
LOG_LOSS_ON_TIME_RE = re.compile(r"\b(?:loses|forfeits)\s+on\s+time\b", re.IGNORECASE)
LOG_OTHER_FAULT_RE = re.compile(
    r"\b(?:disconnect|illegal\s+move|stalls)\b", re.IGNORECASE
)
LOG_AFFINITY_FAIL_RE = re.compile(
    r"(?:affinity.*(?:fail|error|warn|unable)|(?:fail|error|unable).*affinity)",
    re.IGNORECASE,
)


def _parse_hms_or_seconds_ms(text: str) -> float:
    parts = text.split(":")
    if len(parts) == 1:
        return float(parts[0]) * 1000.0
    if len(parts) == 2:
        minutes = int(parts[0])
        seconds = float(parts[1])
        return (minutes * 60.0 + seconds) * 1000.0
    if len(parts) == 3:
        hours = int(parts[0])
        minutes = int(parts[1])
        seconds = float(parts[2])
        return (hours * 3600.0 + minutes * 60.0 + seconds) * 1000.0
    raise Refused(f"Unrecognized time format: {text!r}")


def parse_cyclic_control(tc: str) -> tuple[int, float, float]:
    """Parse a cyclic Cute-Chess/PGN TimeControl into (period_moves, period_ms, inc_ms)."""
    raw = tc.strip()
    if not raw or raw in {"-", "?"}:
        raise Refused(f"Missing or non-cyclic TimeControl: {tc!r}")
    stages = STAGE_SPLIT_RE.split(raw)
    first = stages[0].strip()
    if "/" not in first:
        raise Refused(f"TimeControl {tc!r} is not cyclic (missing moves/time '/').")
    match = CYCLIC_STAGE_RE.fullmatch(first)
    if not match:
        raise Refused(f"Could not parse cyclic TimeControl {tc!r}.")
    moves = int(match.group("moves"))
    period_ms = _parse_hms_or_seconds_ms(match.group("time"))
    inc_ms = float(match.group("inc")) * 1000.0 if match.group("inc") else 0.0
    if moves <= 0 or period_ms <= 0 or inc_ms < 0:
        raise Refused(f"Non-positive cyclic TimeControl parameters in {tc!r}.")
    return moves, period_ms, inc_ms


def _parse_value_ms(val: str, unit: str | None) -> float:
    if ":" in val:
        neg = val.startswith("-")
        mag = _parse_hms_or_seconds_ms(val[1:] if neg else val)
        return -mag if neg else mag
    num = float(val)
    if unit == "s":
        return num * 1000.0
    return num


def parse_fastchess_comment(comment: str) -> dict:
    """Parse one fastchess move comment for elapsed time, timeleft, latency, and faults."""
    text = (comment or "").strip()
    if not text:
        return {
            "is_book": False,
            "elapsed_ms": None,
            "tl_ms": None,
            "latency_ms": None,
            "time_forfeit": False,
            "forfeit_color": None,
            "other_fault": None,
        }
    if BOOK_RE.fullmatch(text):
        return {
            "is_book": True,
            "elapsed_ms": None,
            "tl_ms": None,
            "latency_ms": None,
            "time_forfeit": False,
            "forfeit_color": None,
            "other_fault": None,
        }
    elapsed_ms = None
    st_match = SCORE_TIME_RE.search(text)
    if st_match:
        elapsed_ms = float(st_match.group("sec")) * 1000.0

    tl_ms = None
    tl_match = TL_RE.search(text)
    if tl_match:
        tl_ms = _parse_value_ms(tl_match.group("val"), tl_match.group("unit"))

    latency_ms = None
    lat_match = LATENCY_RE.search(text)
    if lat_match:
        latency_ms = _parse_value_ms(lat_match.group("val"), lat_match.group("unit"))

    tf_match = TIME_FORFEIT_COMMENT_RE.search(text)
    time_forfeit = tf_match is not None
    forfeit_color = tf_match.group("color").lower() if (tf_match and tf_match.group("color")) else None

    of_match = OTHER_FAULT_COMMENT_RE.search(text)
    other_fault = of_match.group(0).lower() if of_match else None

    return {
        "is_book": False,
        "elapsed_ms": elapsed_ms,
        "tl_ms": tl_ms,
        "latency_ms": latency_ms,
        "time_forfeit": time_forfeit,
        "forfeit_color": forfeit_color,
        "other_fault": other_fault,
    }


FORM_FASTCHESS = "fastchess"
FORM_COLOSSEUM = "colosseum"
COLOSSEUM_TIME_RE = re.compile(r"(?:^|\s)t=\d+ms(?:\s|$)")


def comment_form(game: chess.pgn.Game) -> str:
    """Which writer's comments a game holds, from its first timed move: a
    Colosseum `t=<ms>ms` field or fastchess's `<score>/<depth> <sec>s`. A game
    with neither has no timed move and reads as fastchess, adding nothing."""
    for node in game.mainline():
        text = node.comment or ""
        if COLOSSEUM_TIME_RE.search(text):
            return FORM_COLOSSEUM
        if SCORE_TIME_RE.search(text):
            return FORM_FASTCHESS
    return FORM_FASTCHESS


def game_cyclic_control(headers, form: str, tc_override: str | None) -> tuple[str, dict]:
    """The control's label and each side's (period_moves, period_ms, inc_ms).

    A fastchess game reads `TimeControl` (or the override) as cute-chess does.
    A Colosseum game reads it as Colosseum writes it, the per-side pair
    included; each side must be on a period control."""
    if form == FORM_FASTCHESS:
        tc_str = tc_override or headers.get("TimeControl", "")
        control = parse_cyclic_control(tc_str)
        return tc_str, {chess.WHITE: control, chess.BLACK: control}
    source = {"TimeControl": tc_override} if tc_override else headers
    try:
        controls = game_control(source)
    except ValueError as error:
        raise Refused(str(error)) from error
    if tc_override or "TimeControl" in source:
        tc_str = source["TimeControl"]
    else:
        tc_str = f"white {source['WhiteTimeControl']}; black {source['BlackTimeControl']}"
    out = {}
    for side, control in controls.items():
        if control.kind != "clock" or control.moves is None:
            raise Refused(f"TimeControl {tc_str!r} is not cyclic for {'white' if side else 'black'}.")
        out[side] = (control.moves, float(control.base_ms), float(control.inc_ms))
    return tc_str, out


# Moves-to-go bands of the spending profile, from the period's start to its
# last move: the mean of time spent over the even share (clock / mtg) per band.
# A budget that spends the even share reads 1 in every band; one that takes
# more early reads above 1 early and falls off towards the period's end.
PROFILE_BANDS = ((31, 40), (21, 30), (11, 20), (4, 10), (2, 3), (1, 1))


def _profile_band(mtg: int) -> str | None:
    for lo, hi in PROFILE_BANDS:
        if lo <= mtg <= hi:
            return f"{lo}-{hi}" if lo != hi else f"{lo}"
    return None


def _new_bucket() -> dict:
    return {
        "games": 0,
        "wins": 0,
        "draws": 0,
        "losses": 0,
        "moves": 0,
        "positive_clock_moves": 0,
        "eligible_3share_moves": 0,
        "past_3x_even_share": 0,
        "past_3x_even_share_eligible": 0,
        "past_3x_nominal_share": 0,
        "period_end_clocks_ms": [],
        "latencies_ms": [],
        "time_losses": 0,
        "other_faults": 0,
        "clock_sources": set(),
        "profile": {},
    }


def _percentile(sorted_vals: list[float], pct: float) -> float | None:
    if not sorted_vals:
        return None
    if len(sorted_vals) == 1:
        return round(sorted_vals[0], 3)
    idx = (len(sorted_vals) - 1) * pct
    lo = math.floor(idx)
    hi = math.ceil(idx)
    if lo == hi:
        return round(sorted_vals[lo], 3)
    frac = idx - lo
    return round(sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac, 3)


def _summarize_bucket(b: dict) -> dict:
    clocks = sorted(b["period_end_clocks_ms"])
    lats = sorted(b["latencies_ms"])
    sources = sorted(b["clock_sources"])
    if not sources:
        clock_source = None
    elif len(sources) == 1:
        clock_source = sources[0]
    else:
        clock_source = "mixed"

    pos_moves = b["positive_clock_moves"]
    elig_moves = b["eligible_3share_moves"]
    total_moves = b["moves"]
    return {
        "games": b["games"],
        "wins": b["wins"],
        "draws": b["draws"],
        "losses": b["losses"],
        "moves": total_moves,
        "positive_clock_moves": pos_moves,
        "eligible_3share_moves": elig_moves,
        "past_3x_even_share": b["past_3x_even_share"],
        "past_3x_even_share_rate": (
            round(b["past_3x_even_share"] / pos_moves, 6) if pos_moves else None
        ),
        "past_3x_even_share_eligible": b["past_3x_even_share_eligible"],
        "past_3x_even_share_eligible_rate": (
            round(b["past_3x_even_share_eligible"] / elig_moves, 6) if elig_moves else None
        ),
        "past_3x_nominal_share": b["past_3x_nominal_share"],
        "past_3x_nominal_share_rate": (
            round(b["past_3x_nominal_share"] / total_moves, 6) if total_moves else None
        ),
        "period_ends": len(clocks),
        "period_end_median_ms": round(statistics.median(clocks), 3) if clocks else None,
        "period_end_min_ms": round(clocks[0], 3) if clocks else None,
        "period_end_p05_ms": _percentile(clocks, 0.05),
        "period_end_under_20ms": sum(1 for c in clocks if c < 20.0),
        "period_end_under_50ms": sum(1 for c in clocks if c < 50.0),
        "time_losses": b["time_losses"],
        "other_faults": b["other_faults"],
        "clock_source": clock_source,
        "spent_over_even_share": {
            band: {"moves": n, "mean": round(total / n, 4)}
            for band, (total, n) in b["profile"].items()
            if n
        },
        "latency": (
            {
                "count": len(lats),
                "median_ms": round(statistics.median(lats), 3),
                "p95_ms": _percentile(lats, 0.95),
                "max_ms": round(lats[-1], 3),
            }
            if lats
            else None
        ),
    }


def read_pgn(handle, tc_override: str | None = None) -> dict:
    """Parse all games from a fastchess or Colosseum PGN stream and compute cyclic-clock metrics."""
    engines: dict[str, dict] = collections.defaultdict(_new_bucket)
    combined = _new_bucket()
    time_losses_detail: list[dict] = []
    other_faults_detail: list[dict] = []
    games = 0
    controls_seen: set[str] = set()
    forms_seen: set[str] = set()
    clock_disagreements: list[dict] = []
    period_moves_seen: set[int] = set()
    period_ms_seen: set[float] = set()

    while (game := chess.pgn.read_game(handle)) is not None:
        games += 1
        headers = game.headers
        form = comment_form(game)
        forms_seen.add(form)
        tc_str, control = game_cyclic_control(headers, form, tc_override)
        controls_seen.add(tc_str)
        for period_moves, period_ms, _ in control.values():
            period_moves_seen.add(period_moves)
            period_ms_seen.add(period_ms)

        names = {
            chess.WHITE: headers.get("White", "White"),
            chess.BLACK: headers.get("Black", "Black"),
        }
        result = headers.get("Result", "*")
        points = {
            chess.WHITE: {"1-0": 1.0, "0-1": 0.0, "1/2-1/2": 0.5}.get(result),
            chess.BLACK: {"1-0": 0.0, "0-1": 1.0, "1/2-1/2": 0.5}.get(result),
        }

        moves_played = {chess.WHITE: 0, chess.BLACK: 0}
        clock_ms = {side: control[side][1] for side in (chess.WHITE, chess.BLACK)}
        last_move_info: dict[bool, dict] = {}
        comment_forfeit_side: bool | None = None
        comment_other_faults: list[tuple[bool, str]] = []

        board = game.board()
        # A Colosseum search that lost on time before any move was played
        # leaves its forfeit comment on the game itself.
        if form == FORM_COLOSSEUM and FORFEIT.search(game.comment or ""):
            comment_forfeit_side = board.turn
        for node in game.mainline():
            side = board.turn
            if form == FORM_COLOSSEUM:
                fields = move_fields(node.comment)
                if "forfeit" in fields:
                    # The forfeit comment follows the last move played, so the
                    # side that forfeited is the one to move after it.
                    comment_forfeit_side = not side
                timed = not fields.get("book") and "t" in fields
                elapsed_ms = float(fields["t"]) if timed else None
                latency_ms = float(fields["h"]) if "h" in fields else None
            else:
                parsed = parse_fastchess_comment(node.comment or "")
                if parsed["time_forfeit"]:
                    if parsed["forfeit_color"] == "white":
                        comment_forfeit_side = chess.WHITE
                    elif parsed["forfeit_color"] == "black":
                        comment_forfeit_side = chess.BLACK
                    else:
                        comment_forfeit_side = side
                if parsed["other_fault"]:
                    comment_other_faults.append((side, parsed["other_fault"]))
                timed = not parsed["is_book"] and parsed["elapsed_ms"] is not None
                elapsed_ms = parsed["elapsed_ms"]
                latency_ms = parsed["latency_ms"]

            if timed:
                period_moves, period_ms, inc_ms = control[side]
                moves_played[side] += 1
                m_idx = moves_played[side]
                move_in_period = (m_idx - 1) % period_moves + 1
                mtg = period_moves - move_in_period + 1
                clock_before = clock_ms[side]
                recon_after = clock_before - elapsed_ms

                if form == FORM_COLOSSEUM:
                    # Colosseum charges max(0, clock - spent), then credits the
                    # increment and, at a period's end, the next period's time;
                    # c= is that clock. The time left at the period's end is
                    # the clock before both credits.
                    recon_after = max(0.0, recon_after)
                    refill = period_ms if mtg == 1 else 0.0
                    rebuilt = recon_after + inc_ms + refill
                    written = fields.get("c")
                    if written is not None:
                        src = "harness_clock"
                        next_clock = float(written)
                        after_pre_refill = next_clock - inc_ms - refill
                        if abs(next_clock - rebuilt) > C_TOLERANCE_MS:
                            clock_disagreements.append({
                                "game": games, "round": headers.get("Round"), "engine": names[side],
                                "ply": board.ply(), "c_ms": written, "rebuilt_ms": round(rebuilt, 3)})
                    else:
                        src = "reconstructed"
                        after_pre_refill = recon_after
                        next_clock = rebuilt
                elif parsed["tl_ms"] is not None:
                    tl_ms = parsed["tl_ms"]
                    src = "timeleft"
                    if mtg > 1:
                        after_pre_refill = tl_ms
                        next_clock = tl_ms
                    else:
                        expected_pre = recon_after + inc_ms
                        if abs((tl_ms - period_ms) - expected_pre) < abs(tl_ms - expected_pre):
                            after_pre_refill = tl_ms - period_ms
                            next_clock = tl_ms
                        else:
                            after_pre_refill = tl_ms
                            next_clock = tl_ms + period_ms
                else:
                    src = "reconstructed"
                    after_pre_refill = recon_after
                    next_clock = recon_after + inc_ms + (period_ms if mtg == 1 else 0.0)

                clock_ms[side] = next_clock
                last_move_info[side] = {
                    "moves_played": m_idx,
                    "move_in_period": move_in_period,
                    "clock_before_ms": round(clock_before, 3),
                    "elapsed_ms": round(elapsed_ms, 3),
                }

                nominal_share_ms = period_ms / period_moves
                over_nominal = elapsed_ms > 3.0 * nominal_share_ms
                over_even = clock_before > 0.0 and elapsed_ms > 3.0 * (clock_before / mtg)

                for bucket in (engines[names[side]], combined):
                    bucket["moves"] += 1
                    bucket["clock_sources"].add(src)
                    if clock_before > 0.0:
                        bucket["positive_clock_moves"] += 1
                        band = _profile_band(mtg)
                        if band is not None:
                            total, n = bucket["profile"].get(band, (0.0, 0))
                            bucket["profile"][band] = (total + elapsed_ms / (clock_before / mtg), n + 1)
                        if over_even:
                            bucket["past_3x_even_share"] += 1
                    if mtg >= 4:
                        bucket["eligible_3share_moves"] += 1
                        if clock_before > 0.0 and over_even:
                            bucket["past_3x_even_share_eligible"] += 1
                    if over_nominal:
                        bucket["past_3x_nominal_share"] += 1
                    if mtg == 1:
                        bucket["period_end_clocks_ms"].append(after_pre_refill)
                    if latency_ms is not None:
                        bucket["latencies_ms"].append(latency_ms)

            board.push(node.move)

        for side in (chess.WHITE, chess.BLACK):
            bucket = engines[names[side]]
            bucket["games"] += 1
            p = points[side]
            if p == 1.0:
                bucket["wins"] += 1
            elif p == 0.5:
                bucket["draws"] += 1
            elif p == 0.0:
                bucket["losses"] += 1

        combined["games"] += 1
        if result == "1-0":
            combined["wins"] += 1
        elif result == "1/2-1/2":
            combined["draws"] += 1
        elif result == "0-1":
            combined["losses"] += 1

        termination = headers.get("Termination", "").strip().lower()
        is_time_forfeit = termination == "time forfeit" or comment_forfeit_side is not None
        if is_time_forfeit:
            loser_side: bool | None = comment_forfeit_side
            if loser_side is None:
                if result == "1-0":
                    loser_side = chess.BLACK
                elif result == "0-1":
                    loser_side = chess.WHITE
            combined["time_losses"] += 1
            if loser_side is not None:
                engines[names[loser_side]]["time_losses"] += 1
                info = last_move_info.get(loser_side, {})
                time_losses_detail.append(
                    {
                        "game": games,
                        "round": headers.get("Round"),
                        "engine": names[loser_side],
                        "color": "white" if loser_side == chess.WHITE else "black",
                        "moves_played": info.get("moves_played"),
                        "move_in_period": info.get("move_in_period"),
                        "clock_before_ms": info.get("clock_before_ms"),
                        "elapsed_ms": info.get("elapsed_ms"),
                    }
                )
            else:
                time_losses_detail.append(
                    {
                        "game": games,
                        "round": headers.get("Round"),
                        "engine": None,
                        "color": None,
                        "moves_played": None,
                        "move_in_period": None,
                        "clock_before_ms": None,
                        "elapsed_ms": None,
                    }
                )

        # Colosseum writes "abandoned" for a crash or an aborted game and
        # "rules infraction" for an illegal move.
        if termination in {"illegal move", "unterminated", "abandoned", "rules infraction"} \
                or "disconnect" in termination or "stall" in termination:
            fault_side = chess.BLACK if result == "1-0" else chess.WHITE if result == "0-1" else None
            combined["other_faults"] += 1
            if fault_side is not None:
                engines[names[fault_side]]["other_faults"] += 1
            other_faults_detail.append(
                {
                    "game": games,
                    "round": headers.get("Round"),
                    "kind": termination,
                    "engine": names[fault_side] if fault_side is not None else None,
                }
            )
        elif comment_other_faults:
            for fault_side, kind in comment_other_faults:
                combined["other_faults"] += 1
                engines[names[fault_side]]["other_faults"] += 1
                other_faults_detail.append(
                    {
                        "game": games,
                        "round": headers.get("Round"),
                        "kind": kind,
                        "engine": names[fault_side],
                    }
                )

    if games == 0 or combined["moves"] == 0:
        raise Refused(f"No parsed moves found in PGN (games={games}, moves={combined['moves']}).")

    return {
        "games": games,
        "formats": sorted(forms_seen),
        "time_controls": sorted(controls_seen),
        "period_moves": sorted(period_moves_seen),
        "period_ms": sorted(period_ms_seen),
        "combined": _summarize_bucket(combined),
        "engines": {name: _summarize_bucket(bucket) for name, bucket in sorted(engines.items())},
        "time_losses_detail": time_losses_detail,
        "other_faults_detail": other_faults_detail,
        "clock_disagreements": clock_disagreements,
    }


def scan_log(log_path: pathlib.Path) -> dict:
    """Cross-check a fastchess console log for time losses, crashes, and affinity warnings."""
    if not log_path.is_file():
        raise Refused(f"Log file not found: {log_path}")
    text = log_path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    loss_lines = [line.strip() for line in lines if LOG_LOSS_ON_TIME_RE.search(line)]
    fault_lines = [line.strip() for line in lines if LOG_OTHER_FAULT_RE.search(line)]
    affinity_lines = [line.strip() for line in lines if LOG_AFFINITY_FAIL_RE.search(line)]
    timeout_counts = [int(m.group(1)) for m in LOG_TIMEOUTS_RE.finditer(text)]
    crash_counts = [int(m.group(1)) for m in LOG_CRASHED_RE.finditer(text)]
    return {
        "log_path": str(log_path),
        "loses_on_time_lines": len(loss_lines),
        "timeouts_reported": timeout_counts[-1] if timeout_counts else 0,
        "crashed_reported": crash_counts[-1] if crash_counts else 0,
        "other_fault_lines": len(fault_lines),
        "affinity_warning_lines": len(affinity_lines),
        "sample_loss_lines": loss_lines[:10],
        "sample_fault_lines": fault_lines[:10],
        "sample_affinity_lines": affinity_lines[:10],
    }


def read(
    source: pathlib.Path,
    tc_override: str | None = None,
    log_path: pathlib.Path | None = None,
) -> dict:
    """Read a run directory or PGN file (plus optional companion fastchess log)."""
    if source.is_dir():
        pgn_path = source / "games.pgn"
        resolved_log = log_path if log_path is not None else (
            source / "fastchess.log" if (source / "fastchess.log").is_file() else None
        )
    else:
        pgn_path = source
        resolved_log = log_path
    if not pgn_path.is_file():
        raise Refused(f"{source}: PGN file not found ({pgn_path}).")

    with pgn_path.open(encoding="utf-8", errors="replace") as handle:
        report = read_pgn(handle, tc_override=tc_override)
    report["source"] = str(pgn_path)
    if resolved_log is not None:
        report["log_check"] = scan_log(resolved_log)
    else:
        report["log_check"] = None
    return report


def _fmt(val: float | None, spec: str) -> str:
    return "-" if val is None else format(val, spec)


def markdown(report: dict) -> str:
    c = report["combined"]
    lines = [
        f"{report['source']}: {report['games']} games, TC {', '.join(report['time_controls'])}"
        f", comments {', '.join(report['formats'])}",
        "",
        "| Bucket | Moves | Time losses | Period ends | End median (ms) | End min (ms) | <20ms | >3x even share | >3x (mtg>=4) | >3x nominal |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    rows = [("combined", c)] + list(report["engines"].items())
    for label, row in rows:
        even_pct = _fmt(row["past_3x_even_share_rate"] * 100.0 if row["past_3x_even_share_rate"] is not None else None, ".2f")
        elig_pct = _fmt(
            row["past_3x_even_share_eligible_rate"] * 100.0
            if row["past_3x_even_share_eligible_rate"] is not None
            else None,
            ".2f",
        )
        nom_pct = _fmt(
            row["past_3x_nominal_share_rate"] * 100.0
            if row["past_3x_nominal_share_rate"] is not None
            else None,
            ".2f",
        )
        lines.append(
            f"| {label} | {row['moves']:,} | {row['time_losses']} | {row['period_ends']} | "
            f"{_fmt(row['period_end_median_ms'], '.1f')} | {_fmt(row['period_end_min_ms'], '.1f')} | "
            f"{row['period_end_under_20ms']} | {row['past_3x_even_share']} ({even_pct}%) | "
            f"{row['past_3x_even_share_eligible']} ({elig_pct}%) | {row['past_3x_nominal_share']} ({nom_pct}%) |"
        )
    bands = [f"{lo}-{hi}" if lo != hi else f"{lo}" for lo, hi in PROFILE_BANDS]
    lines.append("\nSpent over the even share (clock / moves to go), mean by moves to go:\n")
    lines.append("| Bucket | " + " | ".join(bands) + " |")
    lines.append("|---|" + "---:|" * len(bands))
    for label, row in rows:
        prof = row["spent_over_even_share"]
        cells = [_fmt(prof[b]["mean"] if b in prof else None, ".3f") for b in bands]
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    if c["latency"] is not None:
        lat = c["latency"]
        lines.append(
            f"\nLatency (ms): n={lat['count']:,}, median={lat['median_ms']:.1f}, "
            f"p95={lat['p95_ms']:.1f}, max={lat['max_ms']:.1f}"
        )
    if report["clock_disagreements"]:
        first = report["clock_disagreements"][0]
        lines.append(
            f"\nClock disagreements: {len(report['clock_disagreements'])} moves whose c= differs from the "
            f"rebuilt clock by more than {C_TOLERANCE_MS} ms; the first in game {first['game']} at ply "
            f"{first['ply']}: c={first['c_ms']} ms, rebuilt {first['rebuilt_ms']} ms"
        )
    if report["log_check"] is not None:
        lc = report["log_check"]
        lines.append(
            f"\nLog cross-check ({lc['log_path']}): loses_on_time_lines={lc['loses_on_time_lines']}, "
            f"timeouts={lc['timeouts_reported']}, crashed={lc['crashed_reported']}, "
            f"other_fault_lines={lc['other_fault_lines']}, affinity_warnings={lc['affinity_warning_lines']}"
        )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("sources", nargs="+", type=pathlib.Path)
    parser.add_argument("--tc", help="Override TimeControl header (e.g. 40/1 or 40/10)")
    parser.add_argument("--log", type=pathlib.Path, help="Companion fastchess console log")
    parser.add_argument("--json", type=pathlib.Path, help="Write JSON report")
    args = parser.parse_args(argv)
    if args.log and len(args.sources) != 1:
        print("REFUSED: --log can only be used with a single source.", file=sys.stderr)
        return 1
    reports = []
    try:
        for source in args.sources:
            reports.append(read(source, tc_override=args.tc, log_path=args.log))
    except Refused as refusal:
        print(f"REFUSED: {refusal}", file=sys.stderr)
        return 1
    if args.json:
        payload = reports[0] if len(reports) == 1 else {"schema": "basilisk-cyclic-clock-v1", "reads": reports}
        args.json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print("\n".join(markdown(r) for r in reports), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
