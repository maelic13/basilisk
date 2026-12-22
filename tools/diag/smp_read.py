"""D.2's readers: what four threads are worth, and why.

    python tools/diag/smp_read.py speed RUN_DIR
    python tools/diag/smp_read.py scaling --engine NAME THREADS_DIR ODDS_DIR [--engine ...]
    python tools/diag/smp_read.py control RUN_DIR REFERENCE_DIR
    python tools/diag/smp_read.py tree BASE.json CAND.json [CAND.json ...]
    python tools/diag/smp_read.py result ROWS.jsonl [ROWS.jsonl ...]

The Elo and the speeds of a run are the runner's own (`colosseum-cli stats`).

`speed` gives R, the speed of arm B over arm A, for the run and for each fifth of its
games, with each side's depth without mate scores. With arm B at four threads and arm
A at one, R is the in-game thread speedup and the leg's validity: threads packed on SMT
siblings read about 2.6 where they read 4 on cores of their own. The leg is VOID when R
is under 3.5 in the run or in any fifth, and the exit status is then 3, which no
failure to read a run gives.

`scaling` prices four threads in an engine's own doublings of time:
D = G4 / G2, the Elo of its threads leg (arm B at four threads against arm A at
one) over that of its time-odds leg (arm B at twice the time), and X = 2^D. The
first --engine is the subject. It is DEFICIENT when its D less the mean of the
others' has its 95% upper bound below 0.

`control` asks whether this host still plays a reference's threads leg as the
kept one did: the two Elo estimates must agree within the 95% interval of their
difference, and the in-game speedups R within 5%.

`tree` reads the main thread's counters of two or more run_suite.py reports of
one depth, the base first and the rest repeats of one candidate: its nodes over
the base's, position by position, the table's hit rate, and how often the
table's root move is not the last iteration's best.

`result` reads replay_games.py rows played with helpers: how often the pool
plays another move than the main thread's, whose result it takes, and how often
only the main thread's iteration label, and not the depth it searched, kept a
deeper helper from being taken.
"""
import argparse
import json
import math
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harness import pinned_cli, run_stats, run_tool  # noqa: E402

PACKED = 3.5  # below it four threads were not on four cores
VOID = 3  # the exit status that says so


def stats(directory):
    """The runner's report of a finished match of two engines."""
    report = run_stats(pinned_cli(), directory)
    if report.get("paired_statistics") is None or report["excluded_games"] or report["unpaired_games"]:
        raise SystemExit(f"{directory}: not a completed match of whole pairs")
    return report


def leg(directory):
    """(Elo of arm B over arm A, its standard error) of a finished two-arm run."""
    elo = stats(directory)["paired_statistics"]["logistic_elo"]
    return -elo["elo"], (elo["upper"] - elo["lower"]) / 2 / 1.96


def speedup(directory):
    return stats(directory)["telemetry"]["sides"]["engine_time_nps_b_over_a"]


def speed(args):
    sides = stats(args.run)["telemetry"]["sides"]
    ratios = [sides["engine_time_nps_b_over_a"]]
    print(f"{args.run}: R {ratios[0]:.3f}, the speed of {sides['engines'][1]} over {sides['engines'][0]}")
    for part in sides["fifths"]:
        a, b = part["engines"]
        ratios.append(b["engine_time_nps"] / a["engine_time_nps"])
        print(f"  fifth {part['fifth']}: {part['games']} games, R {ratios[-1]:.3f}, depth without mate scores "
              f"{a['non_mate_depth']:.2f} and {b['non_mate_depth']:.2f}")
    if min(ratios) < PACKED:
        print(f"VOID: R under {PACKED} means threads shared a core")
        return VOID
    return 0


def doublings(threads, odds):
    """D = G4 / G2 and its standard error by the delta method."""
    (g4, s4), (g2, s2) = threads, odds
    if g2 - 1.96 * s2 <= 0:
        raise SystemExit("the time-odds leg shows no resolved gain, so it cannot price anything")
    return g4 / g2, math.sqrt(s4 ** 2 / g2 ** 2 + g4 ** 2 * s2 ** 2 / g2 ** 4)


def scaling(args):
    if len(args.engine) < 2:
        raise SystemExit("scaling needs the subject and at least one reference")
    rows = []
    for name, threads_dir, odds_dir in args.engine:
        threads, odds = leg(threads_dir), leg(odds_dir)
        d, s = doublings(threads, odds)
        rows.append((name, d, s))
        print(f"{name}: G4 {threads[0]:+.1f} ± {1.96 * threads[1]:.1f}, G2 {odds[0]:+.1f} ± {1.96 * odds[1]:.1f}, "
              f"D {d:.2f} [{d - 1.96 * s:.2f}, {d + 1.96 * s:.2f}], X {2 ** d:.2f}")
    (name, d, s), others = rows[0], rows[1:]
    mean = statistics.fmean(o[1] for o in others)
    spread = math.hypot(s, math.sqrt(sum(o[2] ** 2 for o in others)) / len(others))
    for other, od, os in others:
        print(f"{name} - {other}: {d - od:+.2f} ± {1.96 * math.hypot(s, os):.2f}")
    upper = d - mean + 1.96 * spread
    print(f"{name} - the references' mean: {d - mean:+.2f} ± {1.96 * spread:.2f}: "
          f"{'DEFICIENT' if upper < 0 else 'NOT DEFICIENT'}")


def control(args):
    (g, s), (gr, sr) = leg(args.run), leg(args.reference)
    r, rr = speedup(args.run), speedup(args.reference)
    allowed = 1.96 * math.hypot(s, sr)
    elo_ok, r_ok = abs(g - gr) <= allowed, abs(r / rr - 1) <= 0.05
    print(f"Elo {g:+.1f} against {gr:+.1f}: {g - gr:+.1f}, allowed ±{allowed:.1f}: {'agrees' if elo_ok else 'DIFFERS'}")
    print(f"R {r:.3f} against {rr:.3f}: {100 * (r / rr - 1):+.1f}%, allowed ±5%: {'agrees' if r_ok else 'DIFFERS'}")
    print("CONTROL " + ("PASSED: the imported legs stand" if elo_ok and r_ok else "FAILED: re-play the references"))
    return 0 if elo_ok and r_ok else 1


def interval(values):
    m = statistics.fmean(values)
    half = 1.96 * statistics.stdev(values) / math.sqrt(len(values)) if len(values) > 1 else math.inf
    return m, m - half, m + half


ROOT_WINDOWS = (("first", "an iteration's first window"), ("fl", "after a fail low"), ("fh", "after a fail high"))


def root_moves(rows):
    """The share of root table probes whose move is not the last iteration's best."""
    cells = []
    for key, name in ROOT_WINDOWS:
        probes = sum(c.get(f"root_tt_probe_{key}", 0) for c in rows)
        wrong = sum(c.get(f"root_tt_mismatch_{key}", 0) for c in rows)
        cells.append(f"{name} {100 * wrong / probes:.1f}% of {probes}" if probes else f"{name} -")
    return "; ".join(cells)


def tree(args):
    reports = [json.loads(Path(p).read_text(encoding="utf-8")) for p in [args.base, *args.cand]]
    if len({(r["depth"], r["hash_mb"], r["suite"], r["positions"]) for r in reports}) != 1:
        raise SystemExit("the reports differ in depth, hash or suite")
    base, *cands = [[rec["counters"] for rec in r["counter_records"]] for r in reports]
    size = lambda c: c["interior_nodes"] + c["qs_nodes"]
    hit = lambda c: 100 * c["tt_hits"] / c["tt_probes"]
    ratio, points = [], []
    for i, b in enumerate(base):
        repeats = [c[i] for c in cands]
        if not (size(b) and b["tt_probes"] and all(size(c) and c["tt_probes"] for c in repeats)):
            continue
        ratio.append(statistics.fmean(math.log(size(c) / size(b)) for c in repeats))
        points.append(statistics.fmean(hit(c) - hit(b) for c in repeats))
    m, lo, hi = (math.exp(v) for v in interval(ratio))
    print(f"depth {reports[0]['depth']}, Hash {reports[0]['hash_mb']}, {len(ratio)} positions, {len(cands)} repeats")
    print(f"main thread's nodes over the base's: {m:.3f} [{lo:.3f}, {hi:.3f}]")
    print("main thread's hit rate less the base's: {:+.1f} points [{:+.1f}, {:+.1f}]".format(*interval(points)))
    print(f"root table move not the last best, base: {root_moves(base)}")
    print(f"                              candidate: {root_moves([c for run in cands for c in run])}")


def share(k, n):
    """A share with its Wilson 95% interval, in percent."""
    p, z = k / n, 1.96
    centre, half = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return f"{100 * p:.1f}% [{100 * (centre - half) / (1 + z * z / n):.1f}, {100 * (centre + half) / (1 + z * z / n):.1f}]"


def result(args):
    for path in args.rows:
        rows = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
        read = [r for r in rows if r["move"] and r["main_move"] and r["main_searched"]]
        if not read:
            raise SystemExit(f"{path}: no row holds the main thread's own move")
        full = sorted(r["hashfull"] or 0 for r in read)
        print(f"{path}: {len(read)} searches of {len(rows)}, hit rate "
              f"{100 * sum(r['tt_hits'] for r in read) / sum(r['tt_probes'] for r in read):.1f}%, "
              f"table filled by one search {full[len(full) // 2] / 10:.1f}% median, "
              f"{full[int(0.9 * (len(full) - 1))] / 10:.1f}% p90")
        print(f"  root table move not the last best: {root_moves(read)}")
        pool = [(r, max(r["thread_depths"][1:])) for r in read if len(r["thread_depths"]) > 1]
        if not pool:
            continue
        n = len(pool)
        print(f"  another move than the main thread's played: {share(sum(r['move'] != r['main_move'] for r, _ in pool), n)}")
        print(f"  a helper completed a deeper iteration than the main thread's label: "
              f"{share(sum(h > r['main_depth'] for r, h in pool), n)}")
        print(f"  a deeper helper was passed over for the main thread's label alone: "
              f"{share(sum(r['main_searched'] < h <= r['main_depth'] for r, h in pool), n)}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("speed")
    s.add_argument("run")
    c = sub.add_parser("scaling")
    c.add_argument("--engine", nargs=3, action="append", required=True, metavar=("NAME", "THREADS", "ODDS"))
    c = sub.add_parser("control")
    c.add_argument("run")
    c.add_argument("reference")
    c = sub.add_parser("tree")
    c.add_argument("base")
    c.add_argument("cand", nargs="+")
    c = sub.add_parser("result")
    c.add_argument("rows", nargs="+")
    args = parser.parse_args(argv)
    return {"speed": speed, "scaling": scaling, "control": control,
            "tree": tree, "result": result}[args.command](args) or 0


if __name__ == "__main__":
    run_tool(main)
