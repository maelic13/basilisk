#!/usr/bin/env python3
"""The evaluation alone against a strong reference, by material class. Zero games.

Static evaluations are scored against Stockfish 19's expected score,
``(W + D/2) / 1000`` at a fixed node count, on positions from the engine's own
games. It says where the evaluation stands; it accepts nothing, its labels
enter no corpus, and a loss against a reference is not Elo.

    python tools/diag/reference_read.py sample --out DIR --pgn GAMES.pgn --positions 10000
    python tools/diag/reference_read.py label --out DIR
    python tools/diag/reference_read.py evaluate --out DIR --tuner head=EXE --tuner c0=EXE
    python tools/diag/reference_read.py read --out DIR
    python tools/diag/reference_read.py races --out DIR2 --net-read tools/results/c74-netread

``sample`` takes at most two positions a game, from the ninth ply on, the side
to move not in check. ``label`` can be stopped and started again. ``evaluate``
asks each tuner for its full static score and Stockfish 11 and Stockfish 16's
classical evaluation for theirs. ``races`` builds the same files from the pawn
endings of the network read's labelled rows instead, and adds the split of
``in_race``.

``read``: a position is quiet when the reference's best move neither captures
nor promotes. Games with an even number fit one logistic scale an evaluation by
cross-entropy; the odd ones are read. Skill is 1 less the cross-entropy over
that of the best constant. A class's margin is the other evaluation's
cross-entropy less the head's, positive when the head is the better, each at
its own overall scale and, beside it, at a scale fitted to the class. Intervals
resample whole games.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

import chess
import chess.pgn
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "tools" / "texel"))
from h_distribution import WDL, Uci  # noqa: E402
from pregame_check import CLASS_ORDER, ending_class  # noqa: E402

ENGINES = Path("D:/chess/engines")
REFERENCE = ENGINES / "stockfish" / "stockfish-19-windows-x86-64-universal.exe"
DONORS = {
    "sf11": (ENGINES / "stockfish" / "stockfish-11-x64-bmi2.exe", {},
             re.compile(r"^Total evaluation:\s+([+-]?\d+\.\d+)\s+\(white side\)")),
    "sf16": (ENGINES / "stockfish-16-x64-bmi2-classical-pgo.exe", {"Use NNUE": "false"},
             re.compile(r"^Classical evaluation\s+([+-]?\d+\.\d+)\s+\(white side\)")),
}
HEAD = "head"
SEED = 900002
PHASE = {chess.KNIGHT: 1, chess.BISHOP: 1, chess.ROOK: 2, chess.QUEEN: 4}
MIN_CLASS = 100


def phase_of(board: chess.Board) -> int:
    return min(24, sum(w * len(board.pieces(p, c)) for p, w in PHASE.items() for c in chess.COLORS))


def in_race(board: chess.Board) -> bool:
    """Some passed pawn's promotion square is out of the enemy king's reach: the rule of the square."""
    for side in chess.COLORS:
        foe, up = not side, 1 if side == chess.WHITE else -1
        king = board.king(foe)
        for pawn in board.pieces(chess.PAWN, side):
            file, rank = chess.square_file(pawn), chess.square_rank(pawn)
            ahead = range(rank + up, 8 if up > 0 else -1, up)
            if any(board.piece_at(chess.square(f, r)) == chess.Piece(chess.PAWN, foe)
                   for f in range(max(0, file - 1), min(7, file + 1) + 1) for r in ahead):
                continue
            steps = min(5, 7 - rank if up > 0 else rank)
            goal = chess.square(file, 7 if up > 0 else 0)
            reach = chess.square_distance(king, goal) - (board.turn == foe)
            if reach > steps:
                return True
    return False


# ---- the stages ---------------------------------------------------------------

def write_positions(out: Path, rows: list[tuple]) -> None:
    out.mkdir(parents=True, exist_ok=True)
    path = out / "positions.csv"
    if path.exists():
        raise SystemExit(f"error: {path} exists; a sample is drawn once")
    with path.open("w", encoding="utf-8", newline="") as sink:
        writer = csv.writer(sink)
        writer.writerow(["id", "game", "split", "fen"])
        writer.writerows(rows)
    print(f"{len(rows)} positions -> {path}")


def sample(args) -> None:
    rng = np.random.default_rng(SEED)
    found = []
    with args.pgn.open(encoding="utf-8") as source:
        number = 0
        while (game := chess.pgn.read_game(source)) is not None:
            if game.headers.get("ColosseumSample", "official") != "official":
                continue
            board, fens = game.board(), []
            for ply, move in enumerate(game.mainline_moves(), 1):
                board.push(move)
                if ply >= 8 and not board.is_check() and any(board.legal_moves):
                    fens.append(board.fen())
            for pick in sorted(rng.permutation(len(fens))[:2]):
                found.append((number, fens[pick]))
            number += 1
    if len(found) < args.positions:
        raise SystemExit(f"error: only {len(found)} positions in {args.pgn}")
    keep = sorted(rng.permutation(len(found))[:args.positions])
    write_positions(args.out, [(i, found[k][0], "", found[k][1]) for i, k in enumerate(keep)])


def races(args) -> None:
    labels = {}
    with (args.net_read / "labels.csv").open(encoding="utf-8") as source:
        for row in csv.DictReader(line for line in source if not line.startswith("#")):
            if row["sample"] == "S1":
                labels[row["id"]] = float(row["white_expected_score"])
    rows, kept, starts = [], [], {}
    with (args.net_read / "sample.csv").open(encoding="utf-8") as source:
        for row in csv.DictReader(line for line in source if not line.startswith("#")):
            if row["id"] not in labels:
                continue
            board = chess.Board(row["fen"])
            if board.occupied != board.pawns | board.kings or not board.pawns or board.is_check():
                continue
            start = starts.setdefault(row["start_id"], len(starts))
            white = labels[row["id"]]
            kept.append((len(rows), white if board.turn == chess.WHITE else 1.0 - white, ""))
            rows.append((len(rows), start, "race" if in_race(board) else "no race", row["fen"]))
    write_positions(args.out, rows)
    with (args.out / "labels-0.csv").open("w", encoding="utf-8", newline="") as sink:
        writer = csv.writer(sink)
        writer.writerow(["id", "expected", "best"])
        writer.writerows(kept)


def load(out: Path, name: str) -> list[dict]:
    with (out / name).open(encoding="utf-8") as source:
        return list(csv.DictReader(source))


def label_shard(task) -> int:
    path, rows, nodes = task
    done = {r["id"] for r in load(path.parent, path.name)} if path.exists() else set()
    todo = [r for r in rows if r["id"] not in done]
    if not todo:
        return 0
    engine = Uci(REFERENCE, {"Threads": "1", "Hash": "64", "UCI_ShowWDL": "true"})
    with path.open("a", encoding="utf-8", newline="") as sink:
        writer = csv.writer(sink)
        if not done:
            writer.writerow(["id", "expected", "best"])
        for row in todo:
            engine.send("ucinewgame")
            engine.send(f"position fen {row['fen']}")
            engine.send(f"go nodes {nodes}")
            lines = engine.until("bestmove")
            wdl = [m for line in lines if (m := WDL.search(line))]
            if not wdl:
                raise RuntimeError(f"no wdl for {row['fen']}")
            win, draw, _ = (int(x) for x in wdl[-1].groups())
            writer.writerow([row["id"], (win + draw / 2) / 1000, lines[-1].split()[1]])
            sink.flush()
    engine.close()
    return len(todo)


def label(args) -> None:
    rows = load(args.out, "positions.csv")
    tasks = [(args.out / f"labels-{w}.csv", rows[w::args.workers], args.nodes) for w in range(args.workers)]
    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        done = sum(pool.map(label_shard, tasks))
    print(f"{done} new labels at {args.nodes:,} nodes")


def tuner_scores(tuner: Path, rows: list[dict], work: Path) -> list[float]:
    probe = work / "probe.txt"
    probe.write_text("".join(f"{r['fen']};0.5\n" for r in rows), encoding="utf-8", newline="\n")
    done = subprocess.run([str(tuner), "--dump-eval", str(probe)], capture_output=True, text=True)
    probe.unlink()
    values = [float(line.split()[0]) for line in done.stdout.splitlines() if line.strip()]
    if done.returncode != 0 or len(values) != len(rows):
        raise SystemExit(f"error: {tuner} scored {len(values)} of {len(rows)} (exit {done.returncode})")
    return values


def donor_scores(name: str, rows: list[dict]) -> list[float | None]:
    exe, options, final = DONORS[name]
    engine, out = Uci(exe, options), []
    for row in rows:
        engine.send(f"position fen {row['fen']}")
        engine.send("eval")
        engine.send("isready")
        found = [m for line in engine.until("readyok") if (m := final.search(line))]
        out.append(100.0 * float(found[-1].group(1)) if found else None)
    engine.close()
    return out


def evaluate(args) -> None:
    rows = load(args.out, "positions.csv")
    columns = {}
    for item in args.tuner:
        name, _, path = item.partition("=")
        columns[name] = tuner_scores(Path(path), rows, args.out)
    if HEAD not in columns:
        raise SystemExit(f"error: give --tuner {HEAD}=EXE")
    for name in DONORS:
        columns[name] = donor_scores(name, rows)
    with (args.out / "evals.csv").open("w", encoding="utf-8", newline="") as sink:
        writer = csv.writer(sink)
        writer.writerow(["id", *columns])
        for i, row in enumerate(rows):
            writer.writerow([row["id"], *("" if c[i] is None else c[i] for c in columns.values())])
    print(f"{len(rows)} positions, {', '.join(columns)}")


# ---- the read -----------------------------------------------------------------

def cross_entropy(y: np.ndarray, x: np.ndarray, scale: float) -> np.ndarray:
    p = np.clip(1.0 / (1.0 + np.exp(-np.clip(x / scale, -60, 60))), 1e-9, 1 - 1e-9)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def fit_scale(y: np.ndarray, x: np.ndarray) -> float:
    low, high = np.log(10.0), np.log(3000.0)
    for _ in range(70):
        a, b = low + (high - low) / 3, high - (high - low) / 3
        if cross_entropy(y, x, np.exp(a)).mean() < cross_entropy(y, x, np.exp(b)).mean():
            high = b
        else:
            low = a
    return float(np.exp((low + high) / 2))


def ranks(x: np.ndarray) -> np.ndarray:
    _, inverse, counts = np.unique(x, return_inverse=True, return_counts=True)
    ends = np.cumsum(counts)
    return (ends - (counts - 1) / 2)[inverse]


def interval(value: np.ndarray, games: np.ndarray, rng, draws: int = 2000) -> list[float]:
    unique, inverse = np.unique(games, return_inverse=True)
    sums, counts = np.bincount(inverse, weights=value), np.bincount(inverse).astype(float)
    means = np.empty(draws)
    for i in range(draws):
        pick = rng.integers(0, len(unique), len(unique))
        means[i] = sums[pick].sum() / counts[pick].sum()
    means.sort()
    return [float(means[int(0.025 * draws)]), float(means[int(0.975 * draws)])]


def read(args) -> None:
    positions, evals = load(args.out, "positions.csv"), {r["id"]: r for r in load(args.out, "evals.csv")}
    labels = {}
    for path in sorted(args.out.glob("labels-*.csv")):
        labels.update({r["id"]: r for r in load(args.out, path.name)})
    names = [n for n in next(iter(evals.values())) if n != "id"]
    y, game, group, quiet, scores = [], [], [], [], {n: [] for n in names}
    for row in positions:
        lab, ev = labels.get(row["id"]), evals[row["id"]]
        if lab is None or any(ev[n] == "" for n in names):
            continue
        board = chess.Board(row["fen"])
        sign = 1.0 if board.turn == chess.WHITE else -1.0
        best = chess.Move.from_uci(lab["best"]) if lab["best"] else None
        y.append(float(lab["expected"]))
        game.append(int(row["game"]))
        group.append(row["split"] or ending_class(row["fen"], phase_of(board)))
        quiet.append(best is None or not (board.is_capture(best) or best.promotion))
        for n in names:
            scores[n].append(sign * float(ev[n]))
    y, game, group, quiet = np.array(y), np.array(game), np.array(group), np.array(quiet)
    scores = {n: np.array(v) for n, v in scores.items()}
    if len(y) < 0.9 * len(positions):
        raise SystemExit(f"error: {len(y)} of {len(positions)} positions have every score")
    report = {"schema": "basilisk-reference-read-v1", "positions": len(positions), "scored": len(y),
              "quiet": int(quiet.sum()), "populations": {}}
    rng = np.random.default_rng(SEED)
    for population, mask in (("quiet", quiet), ("all", np.ones(len(y), bool))):
        fit, test = mask & (game % 2 == 0), mask & (game % 2 == 1)
        scale = {n: fit_scale(y[fit], scores[n][fit]) for n in names}
        loss = {n: cross_entropy(y, scores[n], scale[n]) for n in names}
        mean = np.clip(y[test].mean(), 1e-9, 1 - 1e-9)
        constant = float(-(y[test] * np.log(mean) + (1 - y[test]) * np.log(1 - mean)).mean())
        table = {"rows": int(test.sum()), "evaluations": {}, "classes": []}
        for n in names:
            entry = {"scale": scale[n], "skill": 1.0 - float(loss[n][test].mean()) / constant,
                     "spearman": float(np.corrcoef(ranks(y[test]), ranks(scores[n][test]))[0, 1])}
            if n != HEAD:
                margin = (loss[n] - loss[HEAD])[test]
                entry["margin_skill"] = float(margin.mean()) / constant
                entry["margin_ci"] = [v / constant for v in interval(margin, game[test], rng)]
            table["evaluations"][n] = entry
        order = [c for c in CLASS_ORDER if c in group] + sorted(set(group) - set(CLASS_ORDER))
        for name in order:
            inside = group == name
            if (test & inside).sum() < MIN_CLASS or (fit & inside).sum() < MIN_CLASS:
                continue
            own = {n: cross_entropy(y, scores[n], fit_scale(y[fit & inside], scores[n][fit & inside]))
                   for n in names}
            row = {"class": name, "rows": int((test & inside).sum()),
                   "loss_head": float(loss[HEAD][test & inside].mean()), "margins": {}}
            for n in names:
                if n == HEAD:
                    continue
                row["margins"][n] = {}
                for key, source in (("overall", loss), ("own_scale", own)):
                    margin = (source[n] - source[HEAD])[test & inside]
                    row["margins"][n][key] = {"mean": float(margin.mean()),
                                              "ci": interval(margin, game[test & inside], rng)}
            table["classes"].append(row)
        report["populations"][population] = table
    (args.out / "report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{report['scored']} of {report['positions']} positions scored, {report['quiet']} quiet")
    for population, table in report["populations"].items():
        print(f"\n== {population}: {table['rows']} positions read")
        for n, e in table["evaluations"].items():
            extra = ("" if n == HEAD else f"  head's margin {e['margin_skill']:+.4f} "
                     f"[{e['margin_ci'][0]:+.4f}, {e['margin_ci'][1]:+.4f}]")
            print(f"{n:6} skill {e['skill']:.4f}  spearman {e['spearman']:.3f}  scale {e['scale']:.0f}{extra}")
        for row in table["classes"]:
            cells = "  ".join(
                f"{n} {m['overall']['mean'] * 1e3:+6.2f} (own {m['own_scale']['mean'] * 1e3:+6.2f} "
                f"[{m['own_scale']['ci'][0] * 1e3:+6.2f}, {m['own_scale']['ci'][1] * 1e3:+6.2f}])"
                for n, m in row["margins"].items())
            print(f"{row['class']:24} {row['rows']:5d}  e-3: {cells}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=("sample", "label", "evaluate", "read", "races"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pgn", type=Path)
    parser.add_argument("--positions", type=int, default=10_000)
    parser.add_argument("--nodes", type=int, default=1_000_000)
    parser.add_argument("--workers", type=int, default=15)
    parser.add_argument("--tuner", action="append", default=[], help="name=path; `head` is required")
    parser.add_argument("--net-read", type=Path, default=ROOT / "tools" / "results" / "c74-netread")
    args = parser.parse_args()
    {"sample": sample, "label": label, "evaluate": evaluate, "read": read, "races": races}[args.stage](args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
