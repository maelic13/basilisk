"""Multi-thread read instruments for a Colosseum run directory.

    python tools/diag/smp_read.py sides RUN_DIR [--fifths 5] [--json OUT]
    python tools/diag/smp_read.py placement RUN_DIR SAMPLER_DIR [--hot 60] [--json OUT]
    python tools/diag/smp_read.py scaling --engine NAME THREADS_DIR ODDS_DIR [--engine ...]
    python tools/diag/smp_read.py control RUN_DIR REFERENCE_DIR
    python tools/diag/smp_read.py tree BASE.json CAND.json [CAND.json ...]
    python tools/diag/smp_read.py result ROWS.jsonl [ROWS.jsonl ...]

`sides` reads every move comment `{s=.. d=.. t=..ms h=..ms n=..}` (0.6.0
adds the mover's clock, ` c=..ms`, which it ignores) and gives
each arm (`a`, `b`) its moves, its mate-score moves, its mean depth over all
moves and over non-mate moves, and its NPS = sum n / sum (t - h) over moves
with t > h. R = NPS(b) / NPS(a), over the run and over each fifth of its
games in completion order, each fifth with its UTC window for the sampler.
In a self-relative read (arm B at four threads, arm A at one) R is the
in-game thread speedup, the validity check of the leg: an engine packed on
SMT siblings reads about 2.6 at four threads where it reads 4 sibling-free
(Rarog RAR-M82). Mean depth over all moves is not search depth: in decided
positions a side's mate-score moves stop at depths unrelated to the rest
(Rarog's D.2 audit, 2026-11-02), so the non-mate column is the one to read.

`placement` reads the host sampler's `cpu-*.csv` (tools/host_sampler.ps1)
over the run's window and, per Colosseum slot, the physical cores the slot
uses with all their logical CPUs (`topology.json` from the sampler): each
logical CPU's mean busy share, and on the seconds when at least as many of
those logical CPUs as the slot has cores minus one are above --hot percent
(a multi-thread turn covering most of the second), how many distinct
physical cores the hot ones span. One per core means the threads were
spread; fewer cores than threads means they were packed on siblings.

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
import csv
import hashlib
import json
import math
import re
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from colosseum_recount import recount  # noqa: E402

COMMENT = re.compile(r"\{s=(\S+) d=(\d+) t=(\d+)ms h=(\d+)ms n=(\d+)(?: c=\d+ms)?\}")
TOKEN = re.compile(r"\{[^}]*\}|[^\s{}]+")
MOVE_NUMBER = re.compile(r"^\d+\.(\.\.)?$")
RESULTS = {"1-0", "0-1", "1/2-1/2", "*"}
FEN = re.compile(r'^\[FEN "([^"]*)"\]', re.M)
CPU_COLUMN = re.compile(r"Processor Information\((\d+),(\d+)\)\\% Processor Time$")


def load_games(run):
    """(record, text) per game in completion order, each text hash-checked."""
    raw = (run / "games.pgn").read_bytes()
    records = [json.loads(line) for line in
               (run / "games.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    records.sort(key=lambda r: r["game"]["slot"]["ended_unix_us"])
    out = []
    for r in records:
        off, length = r["pgn"]["offset"], r["pgn"]["length"]
        chunk = raw[off:off + length]
        if hashlib.sha256(chunk).hexdigest() != r["pgn"]["sha256"]:
            raise SystemExit(f"{run}: game {r['game']['number']}'s PGN text does not match its recorded SHA-256")
        out.append((r, chunk.decode("utf-8")))
    return out


def game_moves(text, white_arm):
    """Yield (arm, s, d, t, h, n) for every commented move of one game."""
    fen = FEN.search(text)
    white_to_move = not (fen and fen.group(1).split()[1:2] == ["b"])
    body = "\n".join(line for line in text.splitlines() if not line.startswith("["))
    black_arm = "b" if white_arm == "a" else "a"
    mover = None
    for tok in TOKEN.findall(body):
        if tok.startswith("{"):
            m = COMMENT.match(tok)
            if m and mover is not None:
                s, d, t, h, n = m.groups()
                yield mover, s, int(d), int(t), int(h), int(n)
            continue
        if MOVE_NUMBER.match(tok) or tok in RESULTS:
            continue
        tok = re.sub(r"^\d+\.(\.\.)?", "", tok)
        if not tok:
            continue
        mover = white_arm if white_to_move else black_arm
        white_to_move = not white_to_move


def is_mate(score):
    return not re.fullmatch(r"-?\d+", score)


def side_stats(games):
    acc = {arm: dict(moves=0, mate=0, d_all=0, d_rest=0, rest=0, nodes=0, us=0) for arm in "ab"}
    for record, text in games:
        for arm, s, d, t, h, n in game_moves(text, record["game"]["white"]):
            a = acc[arm]
            a["moves"] += 1
            a["d_all"] += d
            if is_mate(s):
                a["mate"] += 1
            else:
                a["rest"] += 1
                a["d_rest"] += d
            if t > h:
                a["nodes"] += n
                a["us"] += 1000 * (t - h)
    out = {}
    for arm, a in acc.items():
        out[arm] = {
            "moves": a["moves"], "mate_score_moves": a["mate"],
            "depth_all": a["d_all"] / a["moves"] if a["moves"] else None,
            "depth_non_mate": a["d_rest"] / a["rest"] if a["rest"] else None,
            "nps": 1e6 * a["nodes"] / a["us"] if a["us"] else None,
        }
    na, nb = out["a"]["nps"], out["b"]["nps"]
    out["r"] = nb / na if na and nb else None
    return out


def utc(us):
    return datetime.fromtimestamp(us / 1e6, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def sides(args):
    run = Path(args.run)
    games = load_games(run)
    if not games:
        raise SystemExit(f"{run}: no games")
    report = {"run": str(run), "games": len(games), "whole": side_stats(games), "fifths": []}
    unread = [arm for arm in "ab" if not report["whole"][arm]["moves"]]
    if unread:
        raise SystemExit(f"{run}: no move comment of arm {', '.join(unread)} matched {{s= d= t=ms h=ms n= [c=ms]}}")
    k = max(1, args.fifths)
    for i in range(k):
        part = games[i * len(games) // k:(i + 1) * len(games) // k]
        if not part:
            continue
        slots = [r["game"]["slot"] for r, _ in part]
        stats = side_stats(part)
        stats.update(games=len(part), first_utc=utc(min(s["started_unix_us"] for s in slots)),
                     last_utc=utc(max(s["ended_unix_us"] for s in slots)))
        report["fifths"].append(stats)
    w = report["whole"]
    print(f"{run}: {len(games)} games")
    for arm in "ab":
        s = w[arm]
        print(f"  arm {arm}: {s['moves']} moves ({s['mate_score_moves']} mate-score), depth all "
              f"{s['depth_all']:.2f}, non-mate {s['depth_non_mate']:.2f}, NPS {s['nps'] / 1e6:.3f}M")
    print(f"  R = NPS(b) / NPS(a) = {w['r']:.3f}")
    for i, f in enumerate(report["fifths"], 1):
        print(f"  part {i}: {f['games']} games, {f['first_utc']} to {f['last_utc']} UTC, R {f['r']:.3f}, "
              f"non-mate depth a {f['a']['depth_non_mate']:.2f} b {f['b']['depth_non_mate']:.2f}")
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=2), encoding="utf-8")


def read_cpu_csvs(sampler, start, end):
    """Yield {logical cpu: busy %} per one-second sample inside [start, end] (UTC seconds)."""
    for path in sorted(sampler.glob("cpu-*.csv")):
        with open(path, newline="", encoding="utf-8", errors="replace") as f:
            reader = csv.reader(f)
            head = next(reader, None)
            if not head:
                continue
            columns = {}
            for i, h in enumerate(head):
                m = CPU_COLUMN.search(h)
                if m:
                    columns[64 * int(m.group(1)) + int(m.group(2))] = i
            for row in reader:
                try:
                    stamp = datetime.strptime(row[0], "%m/%d/%Y %H:%M:%S.%f").astimezone(timezone.utc).timestamp()
                except (ValueError, IndexError):
                    continue
                if not start <= stamp <= end:
                    continue
                sample = {}
                for cpu, i in columns.items():
                    try:
                        v = float(row[i])
                    except (ValueError, IndexError):
                        continue
                    if 0 <= v <= 101:
                        sample[cpu] = v
                yield sample


def placement(args):
    run, sampler = Path(args.run), Path(args.sampler)
    topology = json.loads((sampler / "topology.json").read_text(encoding="utf-8"))
    core_of = {cpu: i for i, core in enumerate(topology["cores"]) for cpu in core}
    resolved = json.loads((run / "resolved-config.json").read_text(encoding="utf-8"))
    slots = {}
    for slot in resolved["execution"]["slots"]:
        listed = [64 * c["group"] + c["number"] for c in slot["engine_a"]["allocation"]["cpus"]]
        cores = sorted({core_of[c] for c in listed})
        slots[slot["slot_index"]] = (listed, sorted(c for i in cores for c in topology["cores"][i]))
    records = [json.loads(line)["game"]["slot"] for line in
               (run / "games.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    start = min(r["started_unix_us"] for r in records) / 1e6
    end = max(r["ended_unix_us"] for r in records) / 1e6
    busy = defaultdict(lambda: defaultdict(float))
    seconds = Counter()
    spans = defaultdict(Counter)
    for sample in read_cpu_csvs(sampler, start, end):
        for index, (listed, lps) in slots.items():
            if not all(c in sample for c in lps):
                continue
            seconds[index] += 1
            for c in lps:
                busy[index][c] += sample[c]
            hot = [c for c in lps if sample[c] > args.hot]
            if len(hot) >= max(1, len({core_of[c] for c in listed}) - 1):
                spans[index][len({core_of[c] for c in hot})] += 1
    report = {"run": str(run), "sampler": str(sampler), "window_utc": [utc(start * 1e6), utc(end * 1e6)], "slots": []}
    print(f"{run}: sampler {sampler}, {report['window_utc'][0]} to {report['window_utc'][1]} UTC")
    for index in sorted(slots):
        listed, lps = slots[index]
        n = seconds[index]
        if not n:
            print(f"  slot {index}: no complete sample in the window")
            continue
        means = {c: busy[index][c] / n for c in lps}
        hist = spans[index]
        total = sum(hist.values())
        report["slots"].append({"slot": index, "listed": listed, "seconds": n,
                                "mean_busy": {str(c): round(v, 1) for c, v in means.items()},
                                "turn_seconds": total, "cores_spanned": {str(k): v for k, v in sorted(hist.items())}})
        per = " ".join(f"{c}{'*' if c in listed else ''}:{means[c]:.0f}" for c in lps)
        dist = " ".join(f"{k} cores {100 * v / total:.1f}%" for k, v in sorted(hist.items())) if total else "-"
        print(f"  slot {index}: {n} s | {per}")
        print(f"          multi-thread-turn seconds {total}: {dist}")
    print("  (* a listed logical CPU; the others are its cores' SMT siblings)")
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=2), encoding="utf-8")


def leg(directory):
    """(Elo of arm B over arm A, its standard error) of a finished two-arm run."""
    r = recount(Path(directory))
    if r["status"] != "completed" or not r["agrees"] or "elo" not in r:
        raise SystemExit(f"{directory}: not a completed run whose recount agrees")
    return -r["elo"], r["elo_error"] / 1.96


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
    r, rr = (side_stats(load_games(Path(d)))["r"] for d in (args.run, args.reference))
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
    s = sub.add_parser("sides")
    s.add_argument("run")
    s.add_argument("--fifths", type=int, default=5)
    s.add_argument("--json")
    p = sub.add_parser("placement")
    p.add_argument("run")
    p.add_argument("sampler")
    p.add_argument("--hot", type=float, default=60.0)
    p.add_argument("--json")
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
    return {"sides": sides, "placement": placement, "scaling": scaling, "control": control,
            "tree": tree, "result": result}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
