#!/usr/bin/env python3
"""Fastchess self-play launcher and reader driver for C.10.6 and C.10.7 (the clock under movestogo).

Runs one pinned Basilisk binary against itself under moves-per-period controls
(Colosseum CLI has no movestogo support) with fastchess `timeleft=true` and
`latency=true`, then parses the resulting PGN and log via
tools/diag/cyclic_clock_read.py.

  --run 40-1   400 games (200 paired openings), tc=40/1,  seed 106001
  --run 40-10  1,000 games (500 paired openings), tc=40/10, seed 106002
  --run fix-40-1   C.10.7's build: 400 games at tc=40/1, seed 106001
  --run fix-40-10  C.10.7's build: 200 games at tc=40/10, seed 106002
  --run read   Re-read every finished leg's directory

Each leg names its build; the launcher refuses a binary whose SHA-256 or
manifest is not that build's.

Usage:
  python tools/run_c106_cyclic.py --run <leg|read> [--dry-run]
"""

from __future__ import annotations

import argparse
import csv
import ctypes
import datetime
import hashlib
import io
import json
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import time

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools" / "diag"))
import cyclic_clock_read as ccr  # noqa: E402

BUILD = {
    "name": "Basilisk C.4 pass",
    "filename": "basilisk-c44-pass-pext-pgo.exe",
    "sha": "40E1E6F6C46768232466E7BED067F51EBDEB3AC35339D4056727E25290F4249C",
    "bench": 3525148,
    "revision": "b2584a7eacc0e0e6545c267fbcd3dac3373ba8ec",
}
BOOK_NAME = "UHO_Lichess_4852_v1.epd"
BOOK_SHA = "7A7F6470615A69C6CF23D565417701D38732876F480AF90D67B42ABADE35644A"
TIMEMARGIN_MS = 20
HASH_MB = 64
THREADS = 1
# The builds a leg may run. BUILD is the selected one; main() sets it from
# the leg. The even-share build is pinned once it is built.
BUILDS = {
    "pass": dict(BUILD),
    "fix": {
        "name": "Basilisk C.10.7 even share",
        "filename": "basilisk-c107-fix-pext-pgo.exe",
        "sha": "041FB0359227ACE7D79B0BD5D03D205F35A0893EE0024F5E031D80CB7B0962B9",
        "bench": 3525148,
        "revision": "cd11c06fde793b19f15947a999aaf4746fed5c73",
    },
}
LEGS = {
    "40-1": {"tc": "40/1", "games": 400, "rounds": 200, "seed": 106001, "build": "pass", "dir": "c106-40-1"},
    "40-10": {"tc": "40/10", "games": 1000, "rounds": 500, "seed": 106002, "build": "pass", "dir": "c106-40-10"},
    "fix-40-1": {"tc": "40/1", "games": 400, "rounds": 200, "seed": 106001, "build": "fix", "dir": "c107-40-1"},
    "fix-40-10": {"tc": "40/10", "games": 200, "rounds": 100, "seed": 106002, "build": "fix", "dir": "c107-40-10"},
}


def select_build(leg: str) -> None:
    """Make the leg's build the pinned one, refusing a build not yet pinned."""
    chosen = BUILDS[LEGS[leg]["build"]]
    if not chosen["sha"] or not chosen["revision"]:
        raise Refused(f"PROVENANCE MISMATCH - the {LEGS[leg]['build']!r} build is not pinned yet.")
    BUILD.clear()
    BUILD.update(chosen)
COMPETING_PROCESS_TOKENS = ("basilisk", "rarog", "stockfish", "fastchess", "colosseum")
FASTCHESS_MIN_WINDOWS_VERSION = (1, 7, 0)
NOISE_LINE_PATTERNS = (
    re.compile(r"^\s*Started game \d+ of"),
    re.compile(r"^\s*Score of .+ vs .+:\s*\d+ - \d+ - \d+"),
)
FINISHED_GAME_RE = re.compile(r"^\s*Finished game \d")
ANOMALY_RE = re.compile(r"(on time|timeout|disconnect|illegal|crash|forfeit|stall)", re.IGNORECASE)
AFFINITY_FAIL_RE = re.compile(
    r"(?:affinity.*(?:fail|error|warn|unable)|(?:fail|error|unable).*affinity)",
    re.IGNORECASE,
)


class Refused(Exception):
    pass


def sha256_file(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def resolve_common_root(repo: pathlib.Path = REPO) -> pathlib.Path:
    """Resolve the shared repository root across git worktrees."""
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "--git-common-dir"],
            capture_output=True,
            text=True,
            check=True,
        )
        common_dir = pathlib.Path(proc.stdout.strip())
        if not common_dir.is_absolute():
            common_dir = (repo / common_dir).resolve()
        else:
            common_dir = common_dir.resolve()
        return common_dir.parent
    except (OSError, subprocess.CalledProcessError):
        return repo


def resolve_engine_path(explicit: pathlib.Path | None = None, repo: pathlib.Path = REPO) -> pathlib.Path:
    if explicit is not None:
        return explicit.resolve()
    local = repo / "tools" / "test_engines" / BUILD["filename"]
    if local.is_file():
        return local
    common = resolve_common_root(repo) / "tools" / "test_engines" / BUILD["filename"]
    if common.is_file():
        return common
    return local


def parse_manifest(path: pathlib.Path) -> dict[str, str]:
    if not path.is_file():
        raise Refused(f"PROVENANCE MISMATCH - missing build manifest {path}.")
    fields: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip()] = value.strip()
    return fields


def check_build(engine_path: pathlib.Path) -> dict[str, str]:
    """Verify the pinned engine binary hash and its sibling build manifest."""
    if not engine_path.is_file():
        raise Refused(f"PROVENANCE MISMATCH - no binary at {engine_path}.")
    actual_sha = sha256_file(engine_path)
    if actual_sha != BUILD["sha"]:
        raise Refused(f"PROVENANCE MISMATCH - {engine_path} is {actual_sha}, not {BUILD['sha']}.")
    manifest_path = engine_path.with_suffix(".manifest.txt")
    fields = parse_manifest(manifest_path)
    want = {
        "revision": BUILD["revision"],
        "dirty_diff": "clean",
        "bench": str(BUILD["bench"]),
        "binary_sha256": BUILD["sha"],
        "flavor": "pext-pgo-release",
        "arm_option": "none",
    }
    for key, expected in want.items():
        got = fields.get(key, "")
        if got.upper() != expected.upper():
            raise Refused(
                f"PROVENANCE MISMATCH - {manifest_path.name} records {key} {got!r}, not {expected!r}."
            )
    if not fields.get("compiler"):
        raise Refused(f"PROVENANCE MISMATCH - {manifest_path.name} records no compiler.")
    return fields


# ---- Platform-isolated helpers (Windows primary, Linux supported) ----------


def default_fastchess_path(repo: pathlib.Path = REPO) -> pathlib.Path:
    exe_name = "fastchess.exe" if sys.platform == "win32" else "fastchess"
    common_root = resolve_common_root(repo)
    candidates = [
        repo / "tools" / "bin" / exe_name,
        common_root / "tools" / "bin" / exe_name,
    ]
    if sys.platform == "win32":
        candidates.insert(0, pathlib.Path(r"D:\chess\fastchess\fastchess.exe"))
    for cand in candidates:
        if cand.is_file():
            return cand
    found = shutil.which("fastchess")
    if found:
        return pathlib.Path(found)
    raise Refused(f"fastchess binary not found (checked {candidates} and PATH).")


def default_book_path(repo: pathlib.Path = REPO) -> pathlib.Path:
    common_root = resolve_common_root(repo)
    candidates = [
        repo / "tools" / "books" / BOOK_NAME,
        common_root / "tools" / "books" / BOOK_NAME,
    ]
    if sys.platform == "win32":
        candidates.append(pathlib.Path(r"D:\chess\books") / BOOK_NAME)
    for cand in candidates:
        if cand.is_file():
            return cand
    raise Refused(f"Opening book {BOOK_NAME} not found (checked {candidates}).")


def check_book(book_path: pathlib.Path) -> str:
    if not book_path.is_file():
        raise Refused(f"PROVENANCE MISMATCH - missing opening book {book_path}.")
    actual = sha256_file(book_path)
    if actual != BOOK_SHA:
        raise Refused(f"PROVENANCE MISMATCH - {book_path} is {actual}, not {BOOK_SHA}.")
    return actual


def check_fastchess_version(path: pathlib.Path) -> str:
    """Verify fastchess runs and satisfies Windows affinity version floor (>= 1.7.0)."""
    if not path.is_file():
        raise Refused(f"fastchess not found at {path}.")
    proc = subprocess.run([str(path), "--version"], capture_output=True, text=True)
    if proc.returncode != 0:
        raise Refused(f"fastchess --version exited with {proc.returncode}: {proc.stderr.strip()}")
    first_line = (proc.stdout or proc.stderr).strip().splitlines()[0] if (proc.stdout or proc.stderr).strip() else ""
    match = re.search(r"(\d+)\.(\d+)\.(\d+)", first_line)
    if not match:
        raise Refused(f"Unrecognized fastchess version string: {first_line!r}.")
    version = tuple(int(g) for g in match.groups())
    if sys.platform == "win32" and version < FASTCHESS_MIN_WINDOWS_VERSION:
        raise Refused(
            f"fastchess {version} is older than {FASTCHESS_MIN_WINDOWS_VERSION} required for Windows affinity."
        )
    return first_line


def _windows_physical_cpus() -> list[tuple[int, int]]:
    """Return [(efficiency_class, lowest_logical_cpu)] for physical cores on Windows."""
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    relation_processor_core = 0
    length = ctypes.c_uint32(0)
    kernel32.GetLogicalProcessorInformationEx(relation_processor_core, None, ctypes.byref(length))
    if length.value == 0:
        raise Refused(f"GetLogicalProcessorInformationEx failed with WinError {ctypes.get_last_error()}.")
    buf = (ctypes.c_ubyte * length.value)()
    if not kernel32.GetLogicalProcessorInformationEx(relation_processor_core, buf, ctypes.byref(length)):
        raise Refused(f"GetLogicalProcessorInformationEx failed with WinError {ctypes.get_last_error()}.")
    raw = bytes(buf[: length.value])
    ptr_size = ctypes.sizeof(ctypes.c_void_p)
    ga_size = ptr_size + 8
    mask_fmt = "<Q" if ptr_size == 8 else "<I"

    cores: list[tuple[int, int]] = []
    offset = 0
    while offset < len(raw):
        relationship, size = struct.unpack_from("<ii", raw, offset)
        if size <= 0 or offset + size > len(raw):
            raise Refused("Invalid Windows CPU topology record.")
        if relationship == relation_processor_core:
            eff_class = raw[offset + 9]
            group_count = struct.unpack_from("<H", raw, offset + 30)[0]
            logical: list[int] = []
            for g in range(group_count):
                ga_off = offset + 32 + g * ga_size
                mask = struct.unpack_from(mask_fmt, raw, ga_off)[0]
                group = struct.unpack_from("<H", raw, ga_off + ptr_size)[0]
                for bit in range(ptr_size * 8):
                    if mask & (1 << bit):
                        logical.append(group * 64 + bit)
            if not logical:
                raise Refused("Windows CPU topology reported a physical core with no logical CPUs.")
            cores.append((eff_class, min(logical)))
        offset += size
    return cores


def _linux_physical_cpus() -> list[tuple[int, int]]:
    """Return [(0, lowest_logical_cpu)] for physical cores on Linux via lscpu."""
    proc = subprocess.run(["lscpu", "-p=CPU,CORE,SOCKET"], capture_output=True, text=True, check=True)
    seen: set[tuple[str, str]] = set()
    cores: list[tuple[int, int]] = []
    for line in proc.stdout.splitlines():
        if not line or line.startswith("#"):
            continue
        cpu_s, core_s, sock_s = line.split(",")[:3]
        key = (sock_s, core_s)
        if key not in seen:
            seen.add(key)
            cores.append((0, int(cpu_s)))
    return cores


def detect_game_cpus() -> tuple[int, list[int]]:
    """Return (physical_core_count, preferred_game_cpus_excluding_cpu0)."""
    if sys.platform == "win32":
        cores = _windows_physical_cpus()
    elif sys.platform.startswith("linux"):
        cores = _linux_physical_cpus()
    else:
        raise Refused(f"Unsupported platform for physical-core detection: {sys.platform}.")
    if not cores:
        raise Refused("No physical CPU cores detected.")
    highest = max(eff for eff, _ in cores)
    preferred = sorted(cpu for eff, cpu in cores if eff == highest)
    if len(preferred) > 1:
        preferred = preferred[1:]  # Leave CPU 0 (interrupts) free, matching harness_common.ps1.
    return len(cores), preferred


def resolve_concurrency_and_affinity(
    requested: int | None = None,
    reserve_cores: int = 2,
    physical_cores: int | None = None,
    game_cpus: list[int] | None = None,
) -> tuple[int, int, str]:
    """Compute physical cores, fastchess concurrency, and comma-separated CPU affinity list."""
    if physical_cores is None or game_cpus is None:
        physical_cores, game_cpus = detect_game_cpus()
    reserve_from_ceiling = max(0, reserve_cores - 1) if physical_cores > 1 else 0
    recommended = max(1, len(game_cpus) - reserve_from_ceiling)
    concurrency = recommended if requested is None else requested
    if concurrency < 1:
        raise Refused(f"Concurrency must be >= 1, got {concurrency}.")
    if concurrency > len(game_cpus):
        raise Refused(
            f"Requested concurrency {concurrency} exceeds available game cores ({len(game_cpus)} "
            f"of {physical_cores} physical cores)."
        )
    chosen = game_cpus[:concurrency]
    return physical_cores, concurrency, ",".join(str(c) for c in chosen)


def _list_competing_processes() -> list[str]:
    my_pid = os.getpid()
    found: list[str] = []
    if sys.platform == "win32":
        proc = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True, check=True)
        for row in csv.reader(io.StringIO(proc.stdout)):
            if len(row) < 2:
                continue
            name = row[0].strip()
            try:
                pid = int(row[1].strip())
            except ValueError:
                continue
            if pid == my_pid:
                continue
            lower = name.lower()
            if any(tok in lower for tok in COMPETING_PROCESS_TOKENS):
                found.append(f"{name} (pid {pid})")
        return found
    if sys.platform.startswith("linux"):
        for entry in pathlib.Path("/proc").iterdir():
            if not entry.name.isdigit():
                continue
            pid = int(entry.name)
            if pid == my_pid:
                continue
            try:
                comm = (entry / "comm").read_text(encoding="utf-8", errors="replace").strip()
            except OSError:
                continue
            if any(tok in comm.lower() for tok in COMPETING_PROCESS_TOKENS):
                found.append(f"{comm} (pid {pid})")
        return found
    raise Refused(f"Unsupported platform for process inspection: {sys.platform}.")


def _sample_cpu_busy_percent(sample_seconds: float = 1.5) -> float:
    if sys.platform == "win32":
        class FILETIME(ctypes.Structure):
            _fields_ = [("dwLowDateTime", ctypes.c_uint32), ("dwHighDateTime", ctypes.c_uint32)]

        def read_times() -> tuple[int, int, int]:
            idle, kernel, user = FILETIME(), FILETIME(), FILETIME()
            if not ctypes.windll.kernel32.GetSystemTimes(
                ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)
            ):
                raise Refused("GetSystemTimes failed.")
            return (
                (idle.dwHighDateTime << 32) | idle.dwLowDateTime,
                (kernel.dwHighDateTime << 32) | kernel.dwLowDateTime,
                (user.dwHighDateTime << 32) | user.dwLowDateTime,
            )

        i1, k1, u1 = read_times()
        time.sleep(sample_seconds)
        i2, k2, u2 = read_times()
        total = (k2 - k1) + (u2 - u1)
        idle = i2 - i1
        if total <= 0:
            return 0.0
        return max(0.0, min(100.0, 100.0 * (total - idle) / total))

    if sys.platform.startswith("linux"):
        def read_proc_stat() -> tuple[int, int]:
            line = pathlib.Path("/proc/stat").read_text(encoding="utf-8").splitlines()[0]
            nums = [int(x) for x in line.split()[1:]]
            idle = nums[3] + (nums[4] if len(nums) > 4 else 0)
            return sum(nums), idle

        t1, i1 = read_proc_stat()
        time.sleep(sample_seconds)
        t2, i2 = read_proc_stat()
        total = t2 - t1
        if total <= 0:
            return 0.0
        return max(0.0, min(100.0, 100.0 * (total - (i2 - i1)) / total))

    raise Refused(f"Unsupported platform for CPU idle check: {sys.platform}.")


def check_host_idle(max_busy_percent: float = 15.0, sample_seconds: float = 1.5) -> dict:
    """Refuse to start games if competing engines/harnesses are running or CPU load is high."""
    competing = _list_competing_processes()
    if competing:
        raise Refused(
            "HOST BUSY - competing engine/harness process(es) active: " + ", ".join(competing)
        )
    busy = _sample_cpu_busy_percent(sample_seconds=sample_seconds)
    if busy > max_busy_percent:
        raise Refused(
            f"HOST BUSY - CPU utilization is {busy:.1f}%, above the {max_busy_percent:.1f}% idle limit."
        )
    return {"busy_percent": round(busy, 2), "competing_processes": []}


# ---- Fastchess invocation --------------------------------------------------


def build_fastchess_argv(
    fastchess_path: pathlib.Path,
    engine_path: pathlib.Path,
    book_path: pathlib.Path,
    pgn_out: pathlib.Path,
    tc: str,
    rounds: int,
    seed: int,
    concurrency: int,
    affinity_cpus: str,
) -> list[str]:
    argv = [
        str(fastchess_path),
        "-engine",
        f"cmd={engine_path}",
        "name=BasiliskA",
        f"option.Hash={HASH_MB}",
        f"option.Threads={THREADS}",
        "-engine",
        f"cmd={engine_path}",
        "name=BasiliskB",
        f"option.Hash={HASH_MB}",
        f"option.Threads={THREADS}",
        "-each",
        f"tc={tc}",
        f"timemargin={TIMEMARGIN_MS}",
        "-openings",
        f"file={book_path}",
        "format=epd",
        "order=random",
        "-rounds",
        str(rounds),
        "-games",
        "2",
        "-repeat",
        "-concurrency",
        str(concurrency),
    ]
    if affinity_cpus:
        argv.extend(["-use-affinity", affinity_cpus])
    argv.extend(
        [
            "-srand",
            str(seed),
            "-ratinginterval",
            "20",
            "-pgnout",
            f"file={pgn_out}",
            "notation=san",
            "append=false",
            "timeleft=true",
            "latency=true",
            "nodes=true",
            "-output",
            "format=fastchess",
        ]
    )
    return argv


def _is_noise_line(line: str) -> bool:
    if any(pat.match(line) for pat in NOISE_LINE_PATTERNS):
        return True
    if FINISHED_GAME_RE.match(line) and not ANOMALY_RE.search(line):
        return True
    return False


def _write_manifest(
    manifest_path: pathlib.Path,
    leg: str,
    cfg: dict,
    engine_path: pathlib.Path,
    engine_fields: dict[str, str],
    book_path: pathlib.Path,
    fastchess_path: pathlib.Path,
    fastchess_version: str,
    physical_cores: int,
    concurrency: int,
    affinity_cpus: str,
    idle_info: dict,
    pgn_out: pathlib.Path,
) -> None:
    lines = [
        f"leg:             {leg}",
        f"time_control:    {cfg['tc']} timemargin={TIMEMARGIN_MS}ms",
        f"games:           {cfg['games']} (rounds={cfg['rounds']}, paired reversed)",
        f"seed:            {cfg['seed']}",
        f"engine:          {engine_path}",
        f"engine_sha256:   {BUILD['sha']}",
        f"engine_revision: {engine_fields.get('revision', BUILD['revision'])}",
        f"engine_bench:    {engine_fields.get('bench', BUILD['bench'])}",
        f"engine_compiler: {engine_fields.get('compiler', '')}",
        f"hash_mb:         {HASH_MB}",
        f"threads:         {THREADS}",
        f"concurrency:     {concurrency}",
        f"physical_cores:  {physical_cores}",
        f"affinity_cpus:   {affinity_cpus}",
        f"host_busy_pct:   {idle_info['busy_percent']}",
        f"book:            {book_path}",
        f"book_sha256:     {BOOK_SHA}",
        f"fastchess:       {fastchess_version}",
        f"fastchess_sha256:{sha256_file(fastchess_path)}",
        f"pgn:             {pgn_out}",
        f"started_utc:     {datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%SZ')}",
    ]
    manifest_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_leg(
    leg: str,
    dry_run: bool,
    engine_path: pathlib.Path,
    book_path: pathlib.Path,
    fastchess_path: pathlib.Path,
    out_dir: pathlib.Path,
    requested_concurrency: int | None,
    max_busy_percent: float,
) -> int:
    cfg = LEGS[leg]
    pgn_out = out_dir / "games.pgn"
    if pgn_out.is_file() and pgn_out.stat().st_size > 0:
        raise Refused(
            f"REFUSING TO OVERWRITE - {pgn_out} already exists and is non-empty. "
            "Use --run read to inspect it or specify another --out-dir."
        )

    engine_fields = check_build(engine_path)
    check_book(book_path)
    fc_version = check_fastchess_version(fastchess_path)
    physical_cores, concurrency, affinity_cpus = resolve_concurrency_and_affinity(
        requested=requested_concurrency
    )
    argv = build_fastchess_argv(
        fastchess_path=fastchess_path,
        engine_path=engine_path,
        book_path=book_path,
        pgn_out=pgn_out,
        tc=cfg["tc"],
        rounds=cfg["rounds"],
        seed=cfg["seed"],
        concurrency=concurrency,
        affinity_cpus=affinity_cpus,
    )

    if dry_run:
        print(f"[DRY RUN] leg={leg} build={BUILD['name']!r} tc={cfg['tc']} games={cfg['games']} seed={cfg['seed']}")
        print(f"  engine:      {engine_path} (sha256 {BUILD['sha']}, bench {BUILD['bench']})")
        print(f"  book:        {book_path} (sha256 {BOOK_SHA})")
        print(f"  fastchess:   {fastchess_path} ({fc_version})")
        print(f"  concurrency: {concurrency} / {physical_cores} physical cores (affinity {affinity_cpus})")
        print(f"  out_dir:     {out_dir}")
        print(f"  argv:        {' '.join(argv)}")
        return 0

    idle_info = check_host_idle(max_busy_percent=max_busy_percent)
    out_dir.mkdir(parents=True, exist_ok=True)
    log_path = out_dir / "fastchess.log"
    manifest_path = out_dir / "manifest.txt"
    _write_manifest(
        manifest_path=manifest_path,
        leg=leg,
        cfg=cfg,
        engine_path=engine_path,
        engine_fields=engine_fields,
        book_path=book_path,
        fastchess_path=fastchess_path,
        fastchess_version=fc_version,
        physical_cores=physical_cores,
        concurrency=concurrency,
        affinity_cpus=affinity_cpus,
        idle_info=idle_info,
        pgn_out=pgn_out,
    )

    print(
        f"Starting leg {leg} ({BUILD['name']}): {cfg['games']} games at {cfg['tc']}, "
        f"concurrency {concurrency} (cpus {affinity_cpus}), host busy {idle_info['busy_percent']}%"
    )
    with log_path.open("w", encoding="utf-8", errors="replace") as log_handle:
        proc = subprocess.Popen(
            argv,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        assert proc.stdout is not None
        for line in proc.stdout:
            log_handle.write(line)
            if not _is_noise_line(line):
                print(line, end="", flush=True)
        returncode = proc.wait()

    if returncode != 0:
        raise Refused(f"fastchess exited with code {returncode}; see {log_path}.")

    log_text = log_path.read_text(encoding="utf-8", errors="replace")
    if AFFINITY_FAIL_RE.search(log_text):
        raise Refused(f"Affinity warning/failure detected in {log_path}.")

    return summarize_dir(out_dir)


def summarize_dir(run_dir: pathlib.Path) -> int:
    report = ccr.read(run_dir)
    md = ccr.markdown(report)
    (run_dir / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (run_dir / "summary.md").write_text(md, encoding="utf-8")
    print()
    print(md, end="")
    return 0


def run_read_mode(out_dir_override: pathlib.Path | None) -> int:
    if out_dir_override is not None:
        return summarize_dir(out_dir_override)
    results_root = REPO / "tools" / "results"
    targets = [results_root / cfg["dir"] for cfg in LEGS.values() if (results_root / cfg["dir"] / "games.pgn").is_file()]
    if not targets:
        raise Refused(f"No finished run directories found under {results_root}.")
    for target in targets:
        summarize_dir(target)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run", required=True, choices=[*LEGS, "read"])
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--engine", type=pathlib.Path)
    parser.add_argument("--book", type=pathlib.Path)
    parser.add_argument("--fastchess", type=pathlib.Path)
    parser.add_argument("--concurrency", type=int)
    parser.add_argument("--out-dir", type=pathlib.Path)
    parser.add_argument("--max-busy-percent", type=float, default=15.0)
    args = parser.parse_args(argv)

    try:
        if args.run == "read":
            return run_read_mode(args.out_dir)
        select_build(args.run)
        engine_path = resolve_engine_path(args.engine)
        book_path = args.book.resolve() if args.book else default_book_path()
        fastchess_path = args.fastchess.resolve() if args.fastchess else default_fastchess_path()
        out_dir = (
            args.out_dir.resolve()
            if args.out_dir
            else (REPO / "tools" / "results" / LEGS[args.run]["dir"])
        )
        return run_leg(
            leg=args.run,
            dry_run=args.dry_run,
            engine_path=engine_path,
            book_path=book_path,
            fastchess_path=fastchess_path,
            out_dir=out_dir,
            requested_concurrency=args.concurrency,
            max_busy_percent=args.max_busy_percent,
        )
    except (Refused, ccr.Refused) as refusal:
        print(f"REFUSED: {refusal}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
