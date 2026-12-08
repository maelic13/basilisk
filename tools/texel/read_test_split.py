#!/usr/bin/env python3
"""The one read of the test splits for a fitted relational vector, before any game.

    python tools/texel/read_test_split.py --run FIT --tuner EXE --out DIR [--rehearse]

``--run`` is a ``fit_relational.py`` run directory that has been baked. The
corpora, K, the base (the seed vector) and the candidate (the fitted one) are
the run's. Every row is scored by both vectors through the tuner's
``--dump-row-lines``, the played scores, and the two are compared row by row
at the fit's K. Positive is the candidate better.

**The figure** is the mean change of the squared error over the corpora's rows
pooled. **The bound** is that change less 1.645 standard deviations of it over
2,000 bootstrap draws of whole starts, seed 720027. A start both corpora hold is
one start. A bound at or under zero is a hold.

**The order is what protects the split.** The same code first reads the two
validation splits, which the fit has already used, and both losses must be the
run's own. Only then are the test splits claimed (``claim_test.py``), all of them
or none: a corpus already claimed stops the read before any claim. ``--rehearse``
ends after the validation part and claims nothing.

Exit status: 0 the bound is above zero (or the rehearsal is complete), 1 a hold,
2 a harness error.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import claim_test  # noqa: E402
import pregame_check as pc  # noqa: E402

SEED, DRAWS, Z = 720027, 2000, 1.645
Refused = pc.Refused


def load_rows(path: Path) -> dict[int, tuple[float, int, str]]:
    """Row line number (1-based, the tuner's) -> result, phase, start."""
    rows: dict[int, tuple[float, int, str]] = {}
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
            rows[number] = (float(fields[header["result"]]), int(fields[header["phase"]]),
                            fields[header["start_id"]])
    return rows


def errors(rows, base, candidate, k_eg: float, k_mg: float) -> dict[str, np.ndarray]:
    """Each scored row's squared error under both vectors, and its start."""
    if len(base[0]) != len(candidate[0]) or not (base[0] == candidate[0]).all():
        raise Refused("the two dumps do not score the same rows")
    if len(np.unique(base[0])) != len(base[0]) or any(n not in rows for n in base[0].tolist()):
        raise Refused("a dumped row is repeated or is not in the row file")
    picked = [rows[n] for n in base[0].tolist()]
    result = np.array([r for r, _, _ in picked])
    k = k_eg + (k_mg - k_eg) * np.array([p for _, p, _ in picked]) / 24.0
    return {"base": pc.squared_error(base[1], result, k), "candidate": pc.squared_error(candidate[1], result, k),
            "start": np.array([s for _, _, s in picked])}


def pooled(parts: dict[str, dict[str, np.ndarray]]) -> dict:
    """The change over every corpus's rows, its deviation over starts, and the bound."""
    base, candidate, start = (np.concatenate([p[key] for p in parts.values()]) for key in ("base", "candidate", "start"))
    gain = base - candidate
    if not len(gain):
        raise Refused("no row was scored")
    _, code = np.unique(start, return_inverse=True)
    sums, counts = np.bincount(code, weights=gain), np.bincount(code).astype(float)
    n, rng, means = len(counts), np.random.default_rng(SEED), np.empty(DRAWS)
    for i in range(DRAWS):
        drawn = np.bincount(rng.integers(0, n, n), minlength=n)
        means[i] = (drawn @ sums) / (drawn @ counts)
    change, sd = float(gain.mean()), float(means.std(ddof=1))
    return {"rows": len(gain), "starts": n, "loss_base": float(base.mean()), "loss_candidate": float(candidate.mean()),
            "change": change, "sd": sd, "bound": change - Z * sd,
            "corpora": {name: {"rows": len(p["base"]), "change": float((p["base"] - p["candidate"]).mean())}
                        for name, p in parts.items()}}


def load_run(run_dir: Path) -> dict:
    """The fit's and its bake's records, held to one vector."""
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    bake_path = run_dir / "bake" / "run.json"
    if not bake_path.exists():
        raise Refused(f"{run_dir} is not baked: the splits are read for the baked vector")
    bake = json.loads(bake_path.read_text(encoding="utf-8"))
    if bake.get("played_hash_baked") != run["played_hash_final"] or "bench_baked" not in bake:
        raise Refused("the bake did not finish on the fit's vector")
    if pc.sha256_file(run_dir / "fitted.txt") != run["fitted_sha256"].upper():
        raise Refused("fitted.txt is not the vector the fit wrote")
    k_eg, k_mg = (float(x) for x in run["K"].split(","))
    return {"record": run, "k_eg": k_eg, "k_mg": k_mg, "base": run_dir / "seed.txt", "candidate": run_dir / "fitted.txt",
            "corpora": {name: Path(c["dir"]) for name, c in run["corpora"].items()}}


def read(tuner: Path, inputs: dict, split: str, out: Path) -> dict:
    out.mkdir()
    parts = {}
    for name, corpus in inputs["corpora"].items():
        published = claim_test.load_manifest(corpus)["output"][split]
        rows = corpus / published["file"]
        if pc.sha256_file(rows) != published["sha256"].upper():
            raise Refused(f"{rows} is not the split its manifest published")
        dumps = []
        for side in ("base", "candidate"):
            lines = out / f"{name}-{side}.lines"
            pc.dump(tuner, inputs[side], rows, lines)
            dumps.append(pc.load_lines(lines))
        parts[name] = errors(load_rows(rows), *dumps, inputs["k_eg"], inputs["k_mg"])
        parts[name]["published"] = published["rows"]
    report = pooled(parts)
    for name, part in parts.items():
        report["corpora"][name]["published_rows"] = part["published"]
    return report


def claim_all(corpora: dict[str, Path], candidate: str) -> None:
    taken = [str(c) for c in corpora.values() if (c / claim_test.CLAIM).exists()]
    if taken:
        raise Refused(f"already claimed, nothing claimed now: {', '.join(taken)}")
    for corpus in corpora.values():
        if claim_test.claim(corpus, candidate, "the pooled loss change against the head before BAS-E72's games"):
            raise Refused(f"{corpus}'s test split could not be claimed")


def render(report: dict, what: str) -> str:
    out = [f"{what}: {report['rows']} rows of {report['starts']} starts; loss {report['loss_base']:.8f} -> "
           f"{report['loss_candidate']:.8f}",
           f"  change {report['change']:+.3e}, sd {report['sd']:.2e}, bound {report['bound']:+.3e}"]
    out += [f"  {name}: {c['change']:+.3e} on {c['rows']} of {c['published_rows']} rows"
            for name, c in report["corpora"].items()]
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--run", type=Path, required=True, help="a baked fit_relational.py run directory")
    parser.add_argument("--tuner", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True, help="a new directory")
    parser.add_argument("--rehearse", action="store_true", help="read the validation splits and claim nothing")
    args = parser.parse_args(argv)
    try:
        inputs = load_run(args.run)
        args.out.mkdir(parents=True, exist_ok=False)
        known = read(args.tuner, inputs, "validation", args.out / "validation")
        want = [float(inputs["record"][key]["loss"]) for key in ("seed_loss", "final_loss")]
        got = [known["loss_base"], known["loss_candidate"]]
        if any(abs(g - w) > pc.LOSS_TOLERANCE for g, w in zip(got, want)):
            raise Refused(f"the validation losses {got[0]:.8f} / {got[1]:.8f} are not the run's "
                          f"{want[0]:.8f} / {want[1]:.8f}; nothing was claimed")
        text, report = render(known, "validation, already used by the fit"), {"validation": known}
        if not args.rehearse:
            claim_all(inputs["corpora"], inputs["record"]["fitted_sha256"])
            report["test"] = test = read(args.tuner, inputs, "test", args.out / "test")
            text += render(test, "test, read once")
            text += ("PASS: the bound is above zero\n" if test["bound"] > 0 else
                     "HOLD: the bound is not above zero; the candidate goes to research before any game\n")
        else:
            text += "a rehearsal: no test split was claimed or read\n"
    except (Refused, OSError, KeyError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    report["inputs"] = {"run": str(args.run), "tuner": str(args.tuner), "tuner_sha256": pc.sha256_file(args.tuner),
                        "candidate_sha256": inputs["record"]["fitted_sha256"], "seed": SEED, "draws": DRAWS, "z": Z}
    (args.out / "report.txt").write_text(text, encoding="utf-8", newline="\n")
    (args.out / "report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    sys.stdout.write(text)
    return 0 if args.rehearse or report["test"]["bound"] > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
