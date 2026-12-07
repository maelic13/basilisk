#!/usr/bin/env python3
"""The pre-game check of a refit: its loss against the base, paired, by phase
and by ending class, with a bootstrap over games, before any game.

Both vectors' played scores are dumped by the tuner's ``--dump-row-lines`` on
the same validation rows, so every row is scored twice and the comparison is
paired. A row's squared error is taken at the fit's frozen K, linear in the
phase. Positive is the candidate better. A band or a class whose 95% interval
lies wholly below zero loses: the check then fails, and the candidate goes to
research before the SPRT.

    python tools/texel/pregame_check.py --run tools/results/fit-<name> \\
        --tuner build/<dir>/texel/basilisk-texel.exe --out DIR

``--run`` reads the corpus, K, the seed vector (the base) and the last
stage's vector (the candidate) from the fit's ``run.json``. It checks the
tuner's hash against the run's; fit.py rebuilds that tuner on the baked
header after the fit and builds are not byte-reproducible, so a tuner with
another hash is accepted only if it reproduces the run's played hashes of the
seed and the final vector on validation. Both losses are then checked against
the run's seed and final losses: a dump of other rows or another model cannot
pass. Without
``--run``, give ``--rows``, ``--base``, ``--candidate``, ``--k-eg`` and
``--k-mg``.

The bootstraps resample games with fixed seeds (1 for the phase table, 7 for
the class table) in a fixed order, so a rerun prints the same table.
Exit status: 0 no band or class loses, 1 one does, 2 a harness error.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

PHASE_BANDS = (("phase 20-24", 20, 24), ("phase 15-19", 15, 19),
               ("phase 10-14", 10, 14), ("phase 5-9", 5, 9),
               ("phase 2-4", 2, 4), ("phase 0-1", 0, 1), ("all", 0, 24))
CLASS_ORDER = ("pawns only", "one minor", "B v B opposite", "B v B same",
               "minor v minor (other)", "phase 2 other", "R v R",
               "phase 3-4 other", "phase 5-8", "phase 9-14", "phase 15-19",
               "phase 20-24")
CLASS_MIN_ROWS = 200
PHASE_SEED, PHASE_DRAWS = 1, 2000
CLASS_SEED, CLASS_DRAWS = 7, 1000
LOSS_TOLERANCE = 5e-9  # run.json prints its losses to 8 decimals


class Refused(Exception):
    """A harness error: the inputs do not belong together."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def ending_class(fen: str, phase: int) -> str:
    """The ending class of a row, by its non-pawn pieces and its phase."""
    board = fen.split()[0]
    white = "".join(sorted(c for c in board if c in "NBRQ"))
    black = "".join(sorted(c for c in board if c in "nbrq")).upper()
    if not white and not black:
        return "pawns only"
    if phase == 1:
        return "one minor"
    if white == "B" and black == "B":
        square, colours = 0, []
        for ch in board:
            if ch == "/":
                continue
            if ch.isdigit():
                square += int(ch)
                continue
            if ch in "Bb":
                colours.append((square // 8 + square % 8) % 2)
            square += 1
        return "B v B opposite" if colours[0] != colours[1] else "B v B same"
    if len(white) == 1 and len(black) == 1 and white in "NB" and black in "NB":
        return "minor v minor (other)"
    if white == "R" and black == "R":
        return "R v R"
    if phase == 2:
        return "phase 2 other"
    if phase in (3, 4):
        return "phase 3-4 other"
    if phase <= 8:
        return "phase 5-8"
    if phase <= 14:
        return "phase 9-14"
    if phase <= 19:
        return "phase 15-19"
    return "phase 20-24"


def load_rows(path: Path) -> dict[int, tuple[float, int, str, str]]:
    """Row line number (1-based, the tuner's) -> result, phase, game, class."""
    rows: dict[int, tuple[float, int, str, str]] = {}
    header = None
    with path.open(encoding="utf-8") as source:
        for number, line in enumerate(source, 1):
            line = line.rstrip("\r\n")
            if not line or line.startswith("#"):
                continue
            fields = line.split(",")
            if header is None:
                header = {name: i for i, name in enumerate(fields)}
                continue
            phase = int(fields[header["phase"]])
            rows[number] = (float(fields[header["result"]]), phase,
                            fields[header["game_id"]],
                            ending_class(fields[header["fen"]], phase))
    return rows


def load_lines(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """A ``--dump-row-lines`` file: row line numbers and played scores."""
    numbers, scores = [], []
    with path.open(encoding="utf-8") as source:
        for line in source:
            number, score, _lazy = line.split()
            numbers.append(int(number))
            scores.append(float(score))
    return np.array(numbers, dtype=np.int64), np.array(scores)


def squared_error(score, result, k):
    return (result - 1.0 / (1.0 + np.exp(-k * score / 400.0))) ** 2


def bootstrap(delta, games, rng, draws):
    """Mean of delta and its 95% interval, resampling whole games."""
    unique, inverse = np.unique(games, return_inverse=True)
    sums = np.bincount(inverse, weights=delta)
    counts = np.bincount(inverse).astype(float)
    m = len(unique)
    out = np.empty(draws)
    for i in range(0, draws, 50):
        idx = rng.integers(0, m, size=(min(50, draws - i), m))
        out[i:i + len(idx)] = sums[idx].sum(1) / counts[idx].sum(1)
    out.sort()
    return float(delta.mean()), float(out[int(.025 * draws)]), float(out[int(.975 * draws)]), m


def own_k(score, result, grid=np.linspace(1.0, 6.0, 501)):
    losses = [squared_error(score, result, k).mean() for k in grid]
    return float(grid[int(np.argmin(losses))])


def analyse(rows, base, candidate, k_eg: float, k_mg: float) -> dict:
    base_numbers, base_scores = base
    cand_numbers, cand_scores = candidate
    if len(base_numbers) != len(cand_numbers) or not (base_numbers == cand_numbers).all():
        raise Refused("the two dumps do not score the same rows")
    missing = [n for n in base_numbers if n not in rows]
    if missing:
        raise Refused(f"dumped rows are not in the row file (line {missing[0]})")
    result = np.array([rows[n][0] for n in base_numbers])
    phase = np.array([rows[n][1] for n in base_numbers])
    games = np.array([rows[n][2] for n in base_numbers])
    klass = np.array([rows[n][3] for n in base_numbers])
    k = k_eg + (k_mg - k_eg) * phase / 24.0
    err_base = squared_error(base_scores, result, k)
    err_cand = squared_error(cand_scores, result, k)
    delta = err_base - err_cand
    report = {
        "rows": int(len(delta)), "games": int(len(np.unique(games))),
        "k_eg": k_eg, "k_mg": k_mg,
        "loss_base": float(err_base.mean()), "loss_candidate": float(err_cand.mean()),
        "labels": {str(key): int(v) for key, v in
                   sorted(collections.Counter(result.tolist()).items())},
        "phases": [], "classes": [],
    }
    rng = np.random.default_rng(PHASE_SEED)
    for name, lo, hi in PHASE_BANDS:
        mask = (phase >= lo) & (phase <= hi)
        if not mask.any():
            continue
        mean, low, high, m = bootstrap(delta[mask], games[mask], rng, PHASE_DRAWS)
        report["phases"].append({
            "band": name, "rows": int(mask.sum()), "games": m,
            "loss_base": float(err_base[mask].mean()),
            "delta": mean, "low": low, "high": high, "loses": high < 0})
    rng = np.random.default_rng(CLASS_SEED)
    for name in CLASS_ORDER:
        mask = klass == name
        if mask.sum() < CLASS_MIN_ROWS:
            continue
        mean, low, high, m = bootstrap(delta[mask], games[mask], rng, CLASS_DRAWS)
        report["classes"].append({
            "class": name, "rows": int(mask.sum()), "games": m,
            "draws": float(np.mean(result[mask] == .5)),
            "model_k": float(k[mask].mean()),
            "own_k_base": own_k(base_scores[mask], result[mask]),
            "own_k_candidate": own_k(cand_scores[mask], result[mask]),
            "loss_base": float(err_base[mask].mean()),
            "delta": mean, "low": low, "high": high, "loses": high < 0})
    report["losing"] = ([p["band"] for p in report["phases"] if p["loses"]]
                        + [c["class"] for c in report["classes"] if c["loses"]])
    return report


def render(report: dict) -> str:
    out = [f"rows {report['rows']}  L(base)={report['loss_base']:.8f}  "
           f"L(candidate)={report['loss_candidate']:.8f}  "
           f"delta={report['loss_base'] - report['loss_candidate']:+.3e}",
           f"K_eg {report['k_eg']}  K_mg {report['k_mg']}  labels {report['labels']}",
           "", "By phase; positive is the candidate better; 95% interval over games:"]
    for p in report["phases"]:
        out.append(f"{p['band']:12} rows {p['rows']:6d} games {p['games']:6d}  "
                   f"L(base) {p['loss_base']:.6f}  delta {p['delta']:+.3e}  "
                   f"CI [{p['low']:+.2e}, {p['high']:+.2e}]{'  LOSES' if p['loses'] else ''}")
    out += ["", f"{'class':24} {'rows':>6} {'draws':>6} {'modelK':>6} {'ownK b':>7} "
            f"{'ownK c':>7} {'ratio':>6} {'L(base)':>8} {'delta':>12}  CI"]
    for c in report["classes"]:
        out.append(f"{c['class']:24} {c['rows']:6d} {c['draws']:6.2f} {c['model_k']:6.2f} "
                   f"{c['own_k_base']:7.2f} {c['own_k_candidate']:7.2f} "
                   f"{c['own_k_base'] / c['model_k']:6.2f} {c['loss_base']:8.5f} "
                   f"{c['delta']:+12.2e}  [{c['low']:+.1e}, {c['high']:+.1e}]"
                   f"{'  LOSES' if c['loses'] else ''}")
    out += ["", ("FAIL: loses in " + ", ".join(report["losing"]) + "; report to research before the SPRT")
            if report["losing"] else "PASS: no phase band or ending class loses"]
    return "\n".join(out) + "\n"


def dump(tuner: Path, vector: Path, rows: Path, out: Path) -> None:
    command = [str(tuner), "--init", str(vector), "--dump-row-lines", str(rows), str(out)]
    done = subprocess.run(command, capture_output=True, text=True)
    out.with_suffix(".log").write_text("$ " + " ".join(command) + "\n\n" + done.stdout
                                       + "\n--- stderr ---\n" + done.stderr, encoding="utf-8")
    if done.returncode != 0:
        raise Refused(f"the tuner exited {done.returncode} dumping {vector.name} (log {out.with_suffix('.log')})")


def from_run(run_dir: Path, tuner: Path) -> dict:
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    if run.get("result") != "fitted":
        raise Refused(f"{run_dir} did not fit (result {run.get('result')!r})")
    corpus = Path(run["corpus"]["dir"])
    rows = corpus / run["corpus"]["output"]["validation"]["file"]
    if sha256_file(rows) != run["corpus"]["output"]["validation"]["sha256"].upper():
        raise Refused(f"{rows} is not the run's validation split")
    base = run_dir / "00-seed.txt"
    candidate = run_dir / run["stages"][-1]["vector"]
    actual = sha256_file(tuner)
    if actual == run["binaries"]["tuner_sha256"].upper():
        identity = "the run's tuner by hash"
    else:
        for vector, key in ((base, "played_hash_seed"), (candidate, "played_hash_final")):
            got = played_hash(tuner, vector, rows)
            if got != run[key]:
                raise Refused(f"the tuner {tuner} is not the run's: hash {actual} against "
                              f"{run['binaries']['tuner_sha256']}, and {vector.name}'s played hash "
                              f"{got} against the run's {run[key]}")
        identity = (f"hash {actual}, not the run's; its played hashes of the seed and the final "
                    f"vector are the run's ({run['played_hash_seed']}, {run['played_hash_final']})")
    return {"rows": rows, "base": base, "candidate": candidate,
            "k_eg": float(run["K_eg"]), "k_mg": float(run["K_mg"]), "identity": identity,
            "expect": (float(run["seed_loss"]["loss"]), float(run["final_loss"]["loss"]))}


def played_hash(tuner: Path, vector: Path, rows: Path) -> str:
    """The tuner's played-score hash of a vector on rows, as fit.py records it."""
    done = subprocess.run([str(tuner), "--init", str(vector), "--played-hash", str(rows)],
                          capture_output=True, text=True)
    if done.returncode != 0 or not done.stdout.split():
        raise Refused(f"the tuner exited {done.returncode} hashing {vector.name}")
    return done.stdout.split()[-1]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--run", type=Path, help="a fit.py run directory")
    parser.add_argument("--tuner", type=Path, required=True)
    parser.add_argument("--rows", type=Path)
    parser.add_argument("--base", type=Path)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--k-eg", type=float)
    parser.add_argument("--k-mg", type=float)
    parser.add_argument("--out", type=Path, required=True, help="a new directory")
    args = parser.parse_args(argv)
    try:
        if args.run:
            if any(v is not None for v in (args.rows, args.base, args.candidate, args.k_eg, args.k_mg)):
                raise Refused("--run takes its rows, vectors and K from run.json; give none of them")
            inputs = from_run(args.run, args.tuner)
        else:
            inputs = {"rows": args.rows, "base": args.base, "candidate": args.candidate,
                      "k_eg": args.k_eg, "k_mg": args.k_mg, "expect": None}
            if any(inputs[key] is None for key in ("rows", "base", "candidate", "k_eg", "k_mg")):
                raise Refused("without --run, give --rows, --base, --candidate, --k-eg and --k-mg")
        args.out.mkdir(parents=True, exist_ok=False)
        dump(args.tuner, inputs["base"], inputs["rows"], args.out / "base.lines")
        dump(args.tuner, inputs["candidate"], inputs["rows"], args.out / "candidate.lines")
        report = analyse(load_rows(inputs["rows"]), load_lines(args.out / "base.lines"),
                         load_lines(args.out / "candidate.lines"), inputs["k_eg"], inputs["k_mg"])
        if inputs["expect"] is not None:
            want_base, want_cand = inputs["expect"]
            if (abs(report["loss_base"] - want_base) > LOSS_TOLERANCE
                    or abs(report["loss_candidate"] - want_cand) > LOSS_TOLERANCE):
                raise Refused(f"the losses {report['loss_base']:.8f} / {report['loss_candidate']:.8f} "
                              f"are not the run's {want_base:.8f} / {want_cand:.8f}")
    except (Refused, OSError, KeyError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    report["inputs"] = {key: str(value) for key, value in inputs.items() if key != "expect"}
    report["inputs"]["tuner"] = str(args.tuner)
    text = render(report)
    (args.out / "report.txt").write_text(text, encoding="utf-8")
    (args.out / "report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(text)
    return 1 if report["losing"] else 0


if __name__ == "__main__":
    sys.exit(main())
