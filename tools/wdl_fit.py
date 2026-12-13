#!/usr/bin/env python3
"""Fit the win-rate model behind the printed score to Basilisk's own games.

    python tools/wdl_fit.py GAMES.pgn [...] --engine NAME [NAME] [--out FIT.json]
                            [--bootstrap N] [--check src/win_rate.cpp]
                            [--printed-with src/win_rate.cpp]

The model is Stockfish's (`src/uci.cpp`, `win_rate_params`). For a score `v`
from the side to move, in the engine's internal units, and the material
`m` = pawns + 3 knights + 3 bishops + 5 rooks + 9 queens of both sides,
clamped to [17, 78] and divided by 58,

    P(win)  = 1 / (1 + exp((a(m) - v) / b(m)))
    P(loss) = 1 / (1 + exp((a(m) + v) / b(m)))
    P(draw) = the rest

with `a` and `b` cubics. The engine prints `100 v / a(m)`, so +100 is the
score that wins half the games.

Data: the moves of the named engines in Colosseum PGNs. The move's comment
`s=` is the score the engine printed for the position before it, from its own
side, and the game's result is read from that side. The model is symmetric, so
the match must be even: a stronger or weaker opponent shifts the two
thresholds apart. Name both sides of a match between two versions that share
an evaluation, and their shifts cancel. Left out, and counted: mate
scores, scores of KNOWN_WIN or more (a verdict, not an estimate), positions
outside the material range, and games without a result.

Fit: `a` and `b` for each material count with at least `--min-positions`, by
maximum likelihood; then a cubic through each, weighted by the positions.

With u = 1/b and t = a/b the model is an ordered logit with cutpoints at -t
and +t, whose log-likelihood is concave in (u, t): Newton's method finds the
one maximum from any start.

`--printed-with` is for games of an engine that already prints the scale: it
turns each printed score back into internal units by the constants of the
source that engine was built from.

`--check` fails unless that source holds the fitted constants, and prints both
scales side by side. `--bootstrap` resamples opening pairs, the unit the
games are independent in, and gives 95% intervals.

Exit status: 0, 1 when `--check` finds other constants, 2 when the data cannot
carry a fit.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import chess
import chess.pgn
import numpy as np

MATERIAL_MIN, MATERIAL_MAX, MATERIAL_ANCHOR = 17, 78, 58
KNOWN_WIN = 10000                 # src/eval.h
DECIMALS = 8
SHOWN_MATERIALS = (17, 30, 45, 58, 70, 78)
WEIGHTS = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9}
SCORE = re.compile(r"(?:^|\s)s=(\S+)")


class Refused(Exception):
    """The input cannot carry a fit."""


@dataclass
class Positions:
    """One row a position: its score, material, outcome for the mover, and pair."""
    score: list = field(default_factory=list)
    material: list = field(default_factory=list)
    outcome: list = field(default_factory=list)
    pair: list = field(default_factory=list)
    left_out: dict = field(default_factory=lambda: {
        "mate": 0, "known_win": 0, "material": 0, "no_score": 0, "no_result": 0})
    games: int = 0
    moves: int = 0

    def arrays(self):
        return (np.array(self.score, dtype=float), np.array(self.material, dtype=int),
                np.array(self.outcome, dtype=int), np.array(self.pair, dtype=int))


def material_count(board: chess.Board) -> int:
    return sum(weight * chess.popcount(board.pieces_mask(piece, colour))
               for piece, weight in WEIGHTS.items() for colour in chess.COLORS)


def scaled(material) -> np.ndarray:
    """The cubics' argument."""
    return np.clip(np.asarray(material, dtype=float), MATERIAL_MIN, MATERIAL_MAX) / MATERIAL_ANCHOR


def read_games(paths, engines, printed_with=None) -> Positions:
    rows, seen = Positions(), set()
    pairs: dict[tuple, int] = {}
    for path in paths:
        with open(path, encoding="utf-8") as handle:
            while (game := chess.pgn.read_game(handle)) is not None:
                sides = {colour for colour, name in ((chess.WHITE, "White"), (chess.BLACK, "Black"))
                         if game.headers.get(name) in engines}
                if not sides:
                    continue
                white = {"1-0": 1, "0-1": -1, "1/2-1/2": 0}.get(game.headers.get("Result"))
                if white is None:
                    rows.left_out["no_result"] += 1
                    continue
                key = (str(path), game.headers.get("PairNumber", f"game {rows.games}"),
                       *sorted((game.headers.get("White", ""), game.headers.get("Black", ""))))
                pair = pairs.setdefault(key, len(pairs))
                rows.games += 1
                seen |= {game.headers["White" if side else "Black"] for side in sides}
                board = game.board()
                for node in game.mainline():
                    if board.turn in sides:
                        add_move(rows, board, node.comment, white if board.turn else -white, pair,
                                 printed_with)
                    board.push(node.move)
    if missing := sorted(set(engines) - seen):
        raise Refused(f"no finished game of {', '.join(missing)}")
    return rows


def add_move(rows: Positions, board: chess.Board, comment: str, outcome: int, pair: int,
             printed_with) -> None:
    rows.moves += 1
    found = SCORE.search(comment or "")
    if found is None:
        rows.left_out["no_score"] += 1
        return
    text = found.group(1)
    if text.startswith("#"):
        rows.left_out["mate"] += 1
        return
    if not re.fullmatch(r"-?\d+", text):
        raise Refused(f"unreadable score {text!r} at {board.fen()}")
    score, material = float(text), material_count(board)
    if printed_with is not None:
        score *= float(np.polyval(printed_with[0], scaled(material))) / 100.0
    if abs(score) >= KNOWN_WIN:
        rows.left_out["known_win"] += 1
    elif not MATERIAL_MIN <= material <= MATERIAL_MAX:
        rows.left_out["material"] += 1
    else:
        rows.score.append(score)
        rows.material.append(material)
        rows.outcome.append(outcome)
        rows.pair.append(pair)


def sigmoid(z):
    """1 / (1 + exp(-z)), exact in relative terms far below zero too."""
    with np.errstate(over="ignore"):
        low = np.exp(np.minimum(z, 0.0))
        return np.where(z < 0, low / (1.0 + low), 1.0 / (1.0 + np.exp(-np.maximum(z, 0.0))))


def rates(score, a, b):
    """(win, draw, loss)."""
    score = np.asarray(score, dtype=float)
    win, loss = sigmoid((score - a) / b), sigmoid((-score - a) / b)
    return win, 1.0 - win - loss, loss


class Likelihood:
    """The weighted log-likelihood of (u, t) with its gradient and Hessian.

    The model is symmetric, so every row is turned to a score of zero or more:
    the draw's probability is then a difference of two numbers that are never
    both near one.
    """

    def __init__(self, score, outcome, weight=None):
        self.v = np.abs(np.asarray(score, dtype=float))
        turned = np.where(np.asarray(score) < 0, -np.asarray(outcome), outcome)
        self.win, self.draw, self.loss = turned > 0, turned == 0, turned < 0
        self.weight = np.ones(len(self.v)) if weight is None else np.asarray(weight, dtype=float)

    def __call__(self, u, t):
        x = u * self.v
        above, below = sigmoid(t - x), sigmoid(-t - x)     # P(not win), P(loss)
        p = np.where(self.win, sigmoid(x - t), np.where(self.loss, below, above - below))
        p = np.maximum(p, 1e-300)
        fa, fb = above * (1.0 - above), below * (1.0 - below)
        # d log p / dx and / dt, then the second derivatives, by outcome.
        gx = np.where(self.win, above, np.where(self.loss, below - 1.0, (fb - fa) / p))
        gt = np.where(self.win, -above, np.where(self.loss, below - 1.0, (fa + fb) / p))
        da, db = fa * (1.0 - 2.0 * above), fb * (1.0 - 2.0 * below)
        same = np.where(self.win, -fa, np.where(self.loss, -fb, (da - db) / p))
        hxx = np.where(self.draw, same - gx * gx, same)
        htt = np.where(self.draw, same - gt * gt, same)
        hxt = np.where(self.win, fa, np.where(self.loss, -fb, -(da + db) / p - gx * gt))
        w, v = self.weight, self.v
        value = float(np.sum(w * np.log(p)))
        gradient = np.array([np.sum(w * gx * v), np.sum(w * gt)])
        cross = np.sum(w * hxt * v)
        return value, gradient, np.array([[np.sum(w * hxx * v * v), cross], [cross, np.sum(w * htt)]])


def fit_count(score, outcome, weight=None, start=(200.0, 100.0)) -> tuple[float, float]:
    """(a, b) of one material count."""
    if not 0 < np.count_nonzero(np.asarray(outcome) == 0) < len(outcome):
        raise Refused("a material count needs draws and decided games")
    unit = 100.0                                # scores in hundreds keep u near one
    likelihood = Likelihood(np.asarray(score) / unit, outcome, weight)
    theta = np.array([unit / start[1], start[0] / start[1]])
    value, gradient, hessian = likelihood(*theta)
    for _ in range(100):
        step = -np.linalg.solve(hessian, gradient)
        if float(gradient @ step) < 1e-12 * max(1.0, abs(value)):
            break
        size = 1.0
        while size > 1e-10:
            candidate = theta + size * step
            if np.all(candidate > 0):
                new = likelihood(*candidate)
                if new[0] >= value:
                    break
            size /= 2.0
        else:
            raise Refused("the likelihood has no maximum inside the model")
        theta, (value, gradient, hessian) = candidate, new
    else:
        raise Refused("the fit did not converge")
    return float(theta[1] / theta[0] * unit), float(unit / theta[0])


def fit_counts(score, material, outcome, min_positions, weight=None, start=None) -> list[dict]:
    counts = []
    for count in range(MATERIAL_MIN, MATERIAL_MAX + 1):
        rows = material == count
        if int(rows.sum()) < min_positions:
            continue
        a, b = fit_count(score[rows], outcome[rows], None if weight is None else weight[rows],
                         start.get(count, (200.0, 100.0)) if start else (200.0, 100.0))
        counts.append({"material": count, "positions": int(rows.sum()), "a": a, "b": b})
    if len(counts) < 8:
        raise Refused(f"{len(counts)} material counts hold {min_positions} positions; 8 are needed")
    return counts


def fit_cubics(counts) -> tuple[list[float], list[float]]:
    """The cubics of a and b, highest power first, rounded as they are printed."""
    x = scaled([c["material"] for c in counts])
    w = np.sqrt([c["positions"] for c in counts])          # polyfit squares its weights
    cubics = [[round(float(c), DECIMALS) for c in np.polyfit(x, [c[name] for c in counts], 3, w=w)]
              for name in ("a", "b")]
    every = scaled(range(MATERIAL_MIN, MATERIAL_MAX + 1))
    if min(np.polyval(cubics[0], every).min(), np.polyval(cubics[1], every).min()) <= 0:
        raise Refused("a cubic is not positive at every material")
    return cubics[0], cubics[1]


def log_loss(score, material, outcome, constants) -> float:
    win, draw, loss = rates(score, np.polyval(constants[0], scaled(material)),
                            np.polyval(constants[1], scaled(material)))
    p = np.where(outcome > 0, win, np.where(outcome < 0, loss, draw))
    return float(-np.mean(np.log(np.maximum(p, 1e-300))))


def calibration(score, material, outcome, constants) -> list[dict]:
    """Observed against predicted rates in bands of the printed score."""
    a, b = np.polyval(constants[0], scaled(material)), np.polyval(constants[1], scaled(material))
    predicted, printed = rates(score, a, b), 100.0 * score / a
    edges = [-np.inf, -400, -300, -200, -150, -125, -100, -75, -50, -25, -5,
             5, 25, 50, 75, 100, 125, 150, 200, 300, 400, np.inf]
    bands = []
    for low, high in zip(edges, edges[1:]):
        rows = (printed >= low) & (printed < high)
        if rows.any():
            bands.append({"from": None if np.isinf(low) else low, "to": None if np.isinf(high) else high,
                          "positions": int(rows.sum()),
                          "observed": [float(np.mean(outcome[rows] == o)) for o in (1, 0, -1)],
                          "predicted": [float(np.mean(p[rows])) for p in predicted]})
    return bands


def bootstrap(score, material, outcome, pair, min_positions, counts, draws, seed=1) -> dict:
    """95% intervals of a and b at SHOWN_MATERIALS, resampling opening pairs."""
    rng, pairs = np.random.default_rng(seed), int(pair.max()) + 1
    start = {c["material"]: (c["a"], c["b"]) for c in counts}
    x, kept = scaled(SHOWN_MATERIALS), []
    for _ in range(draws):
        weight = np.bincount(rng.integers(0, pairs, pairs), minlength=pairs)[pair]
        drawn = fit_counts(score, material, outcome, min_positions, weight, start)
        constants = fit_cubics(drawn)
        kept.append([np.polyval(c, x) for c in constants])
    low, high = np.percentile(np.array(kept), [2.5, 97.5], axis=0)
    return {name: [[float(low[i][j]), float(high[i][j])] for j in range(len(x))]
            for i, name in enumerate(("a", "b"))}


def source_constants(text: str) -> tuple[list[float], list[float]]:
    """The cubics compiled into the engine, from its source."""
    found = []
    for name in ("kWinRateA", "kWinRateB"):
        match = re.search(rf"\b{name}\s*\[4\]\s*=\s*\{{([^}}]*)\}}", text)
        values = [float(v) for v in match.group(1).split(",") if v.strip()] if match else []
        if len(values) != 4:
            raise Refused(f"the source does not define {name}[4]")
        found.append(values)
    return found[0], found[1]


def run(args) -> tuple[dict, int]:
    read = lambda path: source_constants(path.read_text(encoding="utf-8"))  # noqa: E731
    rows = read_games(args.pgn, args.engine, read(args.printed_with) if args.printed_with else None)
    score, material, outcome, pair = rows.arrays()
    counts = fit_counts(score, material, outcome, args.min_positions)
    constants = fit_cubics(counts)
    result = {
        "engines": args.engine,
        "pgn": [{"path": str(p), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in args.pgn],
        "printed_with": str(args.printed_with) if args.printed_with else None,
        "games": rows.games, "moves": rows.moves, "positions": len(score), "left_out": rows.left_out,
        "min_positions": args.min_positions, "a": constants[0], "b": constants[1],
        "log_loss": log_loss(score, material, outcome, constants),
        "counts": counts, "calibration": calibration(score, material, outcome, constants),
        "shown_materials": list(SHOWN_MATERIALS),
    }
    if args.bootstrap:
        result["intervals"] = bootstrap(score, material, outcome, pair, args.min_positions, counts,
                                        args.bootstrap)
    status = 0
    if args.check:
        held = read(args.check)
        result["source"] = {"path": str(args.check), "a": held[0], "b": held[1],
                            "equal": held == constants,
                            "log_loss": log_loss(score, material, outcome, held)}
        status = 0 if held == constants else 1
    return result, status


def report(result: dict) -> None:
    print(f"{result['games']} games, {result['moves']} moves of {' and '.join(result['engines'])}: "
          f"{result['positions']} positions fitted; left out " +
          ", ".join(f"{name} {n}" for name, n in result["left_out"].items()))
    counts = result["counts"]
    wanted = MATERIAL_MAX - MATERIAL_MIN + 1
    print(f"{len(counts)} of {wanted} material counts hold {result['min_positions']} positions, "
          f"the least of them {min(c['positions'] for c in counts)}")
    print("kWinRateA:", ", ".join(f"{c:.{DECIMALS}f}" for c in result["a"]))
    print("kWinRateB:", ", ".join(f"{c:.{DECIMALS}f}" for c in result["b"]))
    print(f"mean log loss {result['log_loss']:.5f}")
    x = scaled(result["shown_materials"])
    for name in ("a", "b"):
        values = np.polyval(result[name], x)
        spread = result.get("intervals", {}).get(name)
        print(f"{name} at material: " + "  ".join(
            f"{m}: {v:.1f}" + (f" [{spread[i][0]:.1f}, {spread[i][1]:.1f}]" if spread else "")
            for i, (m, v) in enumerate(zip(result["shown_materials"], values))))
    print("printed score        positions   observed W / D / L     predicted W / D / L")
    for band in result["calibration"]:
        low = "" if band["from"] is None else f"{band['from']:+.0f}"
        high = "" if band["to"] is None else f"{band['to']:+.0f}"
        print(f"{low:>6} to {high:>5} {band['positions']:14d}   " +
              " ".join(f"{p:.3f}" for p in band["observed"]) + "      " +
              " ".join(f"{p:.3f}" for p in band["predicted"]))
    if source := result.get("source"):
        print(f"{source['path']}: " + ("holds the fitted constants" if source["equal"] else "OTHER constants"))
        if not source["equal"]:
            for name in ("a", "b"):
                print(f"  its {name}: " + "  ".join(
                    f"{m}: {v:.1f}" for m, v in zip(result["shown_materials"], np.polyval(source[name], x))))
            print(f"  its mean log loss on these positions {source['log_loss']:.5f}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pgn", nargs="+", type=Path)
    parser.add_argument("--engine", required=True, nargs="+", metavar="NAME",
                        help="the players whose moves are fitted")
    parser.add_argument("--min-positions", type=int, default=1000, help="a material count's least (1000)")
    parser.add_argument("--bootstrap", type=int, default=0, metavar="N", help="draws for the intervals (0: none)")
    parser.add_argument("--printed-with", type=Path, metavar="SOURCE")
    parser.add_argument("--check", type=Path, metavar="SOURCE")
    parser.add_argument("--out", type=Path, help="the whole fit as JSON")
    args = parser.parse_args(argv)
    try:
        result, status = run(args)
    except Refused as error:
        print(f"refused: {error}", file=sys.stderr)
        return 2
    report(result)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    return status


if __name__ == "__main__":
    sys.exit(main())
