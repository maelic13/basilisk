#!/usr/bin/env python3
"""Two arms' endgame brackets read position by position, before a gate's games.

`endgame_budget_bracket.py run` plays the frozen cohort's won positions at three
node budgets, one `truth-<budget>.json` each. Its `veto` lists what is new in a
candidate, which a difference in luck fills as well as a defect does. This
reader asks whether the candidate converts fewer of the same positions:

* An arm **fails a position at a budget** when its `outcome` is not `mated`. A
  mate after a discarded win is a conversion. It **fails the position** when it
  fails at two budgets or more.
* **Hold 1:** an engine anomaly or a malformed record of the candidate, at any
  budget. One of the base stops the read.
* **Hold 2:** among the positions exactly one arm fails, the candidate fails
  more of them than a fair coin would: the exact binomial tail, one-sided,
  under 0.05. Five to nothing is the least that holds.
* **Hold 3:** the candidate runs out of moves (`fifty_move` or `ply_limit`) with
  no discarded win at two budgets or more on a position the base mates at all
  three. The same at one budget is written down with its moves and holds
  nothing.

    python tools/diag/endgame_bracket_read.py read --base DIR --candidate DIR
        [--base-replay REPORT] [--budgets 21000,64000,190000] [--output FILE]
    python tools/diag/endgame_bracket_read.py same --one REPORT --two REPORT

`same` says whether an old run may stand for a new one: the same positions, with
the same outcome and the same moves in each. A base whose budgets were played by
more than one binary is such a run, and `read` takes it only with
`--base-replay`, the lowest budget played again by the base's own build, which
must be the same. Exit status: 0 no hold (or the
same), 1 a hold (or a difference), 2 a harness error.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from endgame_budget_bracket import cohorts_agree, load_arm, parse_budgets  # noqa: E402
from endgame_compare import load_report, paired_families  # noqa: E402
from endgame_vetoes import ANOMALY_OUTCOMES, malformed_record  # noqa: E402

BUDGETS = "21000,64000,190000"
LEVEL = 0.05
OUT_OF_MOVES = ("fifty_move", "ply_limit")


def tail(candidate: int, base: int) -> float:
    """The chance of at least this many of the split positions falling on the
    candidate when each falls on either arm alike."""
    n = candidate + base
    return sum(math.comb(n, k) for k in range(candidate, n + 1)) / 2 ** n


def broken(record: dict) -> str | None:
    malformed = malformed_record(record)
    if malformed:
        return malformed
    return record["outcome"] if record["outcome"] in ANOMALY_OUTCOMES else None


def clean_failure(record: dict) -> bool:
    return record["outcome"] in OUT_OF_MOVES and record["first_discard_ply"] is None


def read(arms: dict[int, dict[str, tuple[dict, dict]]]) -> dict:
    """The holds, from each budget's records: {budget: {label: (base, candidate)}}."""
    budgets = sorted(arms)
    labels = list(arms[budgets[0]])
    if len(budgets) != 3 or any(list(arms[b]) != labels for b in budgets):
        raise ValueError("the read takes three budgets of the same positions")
    faults: dict[str, list[str]] = {"base": [], "candidate": []}
    for b in budgets:
        for label, pair in arms[b].items():
            for arm, record in zip(faults, pair):
                why = broken(record)
                if why:
                    faults[arm].append(f"{label} at {b}: {why}")
    if faults["base"]:
        raise ValueError(f"the base has {len(faults['base'])} broken records, e.g. {faults['base'][0]}")
    result = {"positions": 0, "budgets": budgets, "faults": faults["candidate"], "failed": {"base": 0, "candidate": 0},
              "only_base": [], "only_candidate": [], "clean_failures": {}, "recorded": []}
    if faults["candidate"]:
        result["holds"] = [f"{len(faults['candidate'])} broken records of the candidate"]
        return result
    for label in labels:
        pairs = [arms[b][label] for b in budgets]
        if pairs[0][0].get("theory_wdl") != 2:
            continue
        result["positions"] += 1
        fails = [sum(pair[arm]["outcome"] != "mated" for pair in pairs) for arm in (0, 1)]
        for arm, count in zip(("base", "candidate"), fails):
            result["failed"][arm] += count >= 2
        if (fails[0] >= 2) != (fails[1] >= 2):
            result["only_base" if fails[0] >= 2 else "only_candidate"].append(label)
        if fails[0] == 0:
            clean = [b for b, pair in zip(budgets, pairs) if clean_failure(pair[1])]
            if len(clean) >= 2:
                result["clean_failures"][label] = clean
            for b in clean if len(clean) == 1 else ():
                record = arms[b][label][1]
                result["recorded"].append({"position": label, "budget": b, "outcome": record["outcome"],
                                           "fen": record.get("fen"), "moves": record.get("moves")})
    if not result["positions"]:
        raise ValueError("no position of the cohort is won: nothing was read")
    candidate, base = len(result["only_candidate"]), len(result["only_base"])
    result["sign_test"] = tail(candidate, base)
    result["holds"] = []
    if result["sign_test"] < LEVEL:
        result["holds"].append(f"the candidate alone fails {candidate} positions, the base alone {base}: "
                               f"p {result['sign_test']:.4f}")
    if result["clean_failures"]:
        result["holds"].append(f"{len(result['clean_failures'])} positions run out of moves with the win in hand "
                               f"at two budgets or more, where the base mates at all three")
    return result


def pairs_at(base: dict, candidate: dict) -> dict[str, tuple[dict, dict]]:
    return {f"{family}/{position}": (b, c) for family, rows in paired_families(base, candidate).items()
            for position, b, c in rows}


def cmd_read(args) -> int:
    budgets = parse_budgets(args.budgets)
    arms = [load_arm(directory, budgets) for directory in (args.base, args.candidate)]
    for reports in arms:
        problem = cohorts_agree(reports)
        if problem:
            raise ValueError(problem)
    if len({r["engine_sha256"] for r in arms[1].values()}) != 1:
        raise ValueError("the candidate's budgets were played by more than one engine")
    if args.base_replay:
        replay = load_report(args.base_replay)
        if replay.get("nodes_per_move") != budgets[0] or differences(arms[0][budgets[0]], replay):
            raise ValueError(f"{args.base_replay} is not the base's games at {budgets[0]} nodes")
        print(f"the base's games at {budgets[0]:,} nodes are its replay's, position by position")
    elif len({r["engine_sha256"] for r in arms[0].values()}) != 1:
        raise ValueError("the base's budgets were played by more than one engine: --base-replay must show "
                         "that they play the same games")
    result = read({b: pairs_at(arms[0][b], arms[1][b]) for b in budgets})
    result["engines"] = [reports[budgets[0]]["engine_sha256"] for reports in arms]
    print(f"{result['positions']} won positions at {', '.join(f'{b:,}' for b in budgets)} nodes")
    print(f"failed at two budgets or more: base {result['failed']['base']}, candidate {result['failed']['candidate']}")
    if "sign_test" in result:
        print(f"one arm alone: base {len(result['only_base'])}, candidate {len(result['only_candidate'])}; "
              f"one-sided p {result['sign_test']:.4f}")
    for record in result["recorded"]:
        print(f"recorded, no hold: {record['position']} {record['outcome']} at {record['budget']:,}: {record['fen']}")
    for hold in result["holds"]:
        print(f"HOLD: {hold}")
    print("NO HOLD" if not result["holds"] else "HELD")
    if args.output:
        args.output.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
    return 1 if result["holds"] else 0


def differences(one: dict, two: dict) -> list[str]:
    pairs = pairs_at(one, two)
    if not pairs:
        raise ValueError("the reports share no position")
    if any(not a.get("moves") and a["plies"] for pair in pairs.values() for a in pair):
        raise ValueError("a record has no moves to compare")
    return [label for label, (a, b) in pairs.items()
            if (a["outcome"], a.get("moves")) != (b["outcome"], b.get("moves"))]


def cmd_same(args) -> int:
    one, two = load_report(args.one), load_report(args.two)
    if one.get("nodes_per_move") != two.get("nodes_per_move"):
        raise ValueError(f"{one.get('nodes_per_move')} and {two.get('nodes_per_move')} nodes a move")
    differ = differences(one, two)
    for label in differ[:10]:
        print(f"  {label} differs")
    print(f"{len(differ)} positions differ in outcome or moves" if differ else
          "SAME: every position has the same outcome and moves")
    return 1 if differ else 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("read", help="the holds, from two arms' brackets")
    one.add_argument("--base", type=Path, required=True)
    one.add_argument("--candidate", type=Path, required=True)
    one.add_argument("--base-replay", type=Path)
    one.add_argument("--budgets", default=BUDGETS)
    one.add_argument("--output", type=Path)
    two = commands.add_parser("same", help="whether two reports played the same games")
    two.add_argument("--one", type=Path, required=True)
    two.add_argument("--two", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        return cmd_read(args) if args.command == "read" else cmd_same(args)
    except (OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
