"""Build a Basilisk test engine and write the sidecar that binds it to its source.

    python tools/build_test.py SUFFIX                      a gate build: final PGO, the PEXT tier
    python tools/build_test.py SUFFIX --kind tune          search and evaluation constants as options
    python tools/build_test.py SUFFIX --kind diag          counters, without the tuning options
    python tools/build_test.py SUFFIX --kind profile       a release build with line tables (tools/profile.ps1)
    python tools/build_test.py SUFFIX --arm OPTION=ON      a CMake umbrella option, recorded beside the kind
    python tools/build_test.py SUFFIX --universal          the released x86-64 binary and its four tiers

Every build is configured afresh in build/ of its source tree, with the release's flags
and its own PGO training. The engine is copied to tools/test_engines (or --out), run
once through bench 13 and through the UCI handshake, and described in <name>.json
(tools/harness.py, `Build`). A build of uncommitted changes is marked so, and the
measuring tools refuse it.

--source builds another worktree with this script. --native is for this computer alone,
--gcc uses GCC in place of Clang, and --cxx-flags adds flags to every compile.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import pathlib
import re
import shutil
import subprocess
import time

from harness import ROOT, WINDOWS, Refused, load_project, run_tool, sha256, sidecar_path, this_platform

KINDS = {"release": [], "tune": ["TUNE"], "diag": ["DIAGNOSTIC"], "profile": ["PROFILE_SYMBOLS"]}
TIERS = ("base", "sse41_popcnt", "avx2", "pext")
EXE = ".exe" if WINDOWS else ""
ARM64 = this_platform().endswith("arm64")  # which has one tier


def output(*command: str, cwd: pathlib.Path) -> str:
    return subprocess.run(command, cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def ask(engine: pathlib.Path, commands: str) -> str:
    done = subprocess.run([str(engine)], input=commands, capture_output=True, text=True)
    if done.returncode:
        raise Refused(f"{engine.name} exited {done.returncode}: {(done.stdout + done.stderr)[-400:]}")
    return done.stdout + done.stderr


def bench(engine: pathlib.Path) -> int:
    found = re.findall(r"Nodes searched\s*:\s*(\d+)", ask(engine, "bench 13\nquit\n"))
    if not found or int(found[-1]) <= 0:
        raise Refused(f"{engine.name} printed no bench total")
    return int(found[-1])


def check_options(kind: str, uci: str) -> None:
    """A build has the options its kind says, and no others: a tune build measured
    as a release one would be slower for no visible reason."""
    if not re.search(r"^uciok\s*$", uci, re.MULTILINE):
        raise Refused("the engine did not complete the UCI handshake")
    has = {"diagnostic": "\noption name Diag " in uci, "tuning": "\noption name CoreRfpPerPly " in uci}
    wanted = {"diagnostic": kind in ("tune", "diag"), "tuning": kind == "tune"}
    if wrong := [name for name in has if has[name] != wanted[name]]:
        raise Refused(f"a {kind} build {'has' if has[wrong[0]] else 'lacks'} the {wrong[0]} options")


def cached(build: pathlib.Path, name: str) -> str:
    found = re.search(rf"^{re.escape(name)}:\w+=(.*)$", (build / "CMakeCache.txt").read_text(encoding="utf-8"),
                      re.MULTILINE)
    return found[1] if found else ""


def warn_of_drift(source: pathlib.Path, compiler: str) -> None:
    """Releases build with one LLVM major; a build on another measures another compiler."""
    pinned = (source / ".github" / "windows-clang-version").read_text(encoding="utf-8").strip()
    if WINDOWS and f"clang version {pinned}." not in compiler:
        print(f"WARNING: built with {compiler}, but releases build with LLVM {pinned} "
              "(.github/windows-clang-version)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("suffix")
    parser.add_argument("--kind", choices=KINDS, default="release")
    parser.add_argument("--arm", default="", metavar="OPTION=ON", help="a Boolean CMake option, ON or OFF")
    parser.add_argument("--universal", action="store_true")
    parser.add_argument("--native", action="store_true")
    parser.add_argument("--gcc", action="store_true")
    parser.add_argument("--cxx-flags", default="")
    parser.add_argument("--source", type=pathlib.Path, default=ROOT)
    parser.add_argument("--out", type=pathlib.Path, default=load_project()["test_engines_dir"])
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", args.suffix):
        raise Refused("a suffix has letters, digits, dots, underscores and hyphens")
    option, _, state = args.arm.partition("=")
    if (option or state) and not (re.fullmatch(r"[A-Za-z_]\w*", option) and state.upper() in ("ON", "OFF")):
        raise Refused(f"--arm is OPTION=ON or OPTION=OFF, not {args.arm!r}")
    if (args.universal or args.native) and (args.kind != "release" or option):
        raise Refused("--universal and --native build the release kind without an arm")
    if args.universal and args.native:
        raise Refused("--universal and --native are separate builds")
    source = args.source.resolve()

    # What is built, where, and the engines it leaves: (tier, path in build/, name).
    gcc, state = "-gcc" if args.gcc else "", state.upper()
    pgo = "-pgo-generate" if args.gcc else "-pgo"  # GCC rebuilds in the instrumented tree
    preset, target, flags = "release", "pgo", []
    if args.universal:
        preset, target, folder = "universal", "universal", f"universal{gcc}"
        engines = [("universal", f"{folder}/basilisk-universal{EXE}", f"universal{gcc}-pgo")]
        engines += [(tier, f"{folder}-{tier}{pgo}/basilisk{EXE}", f"{tier}{gcc}-pgo") for tier in TIERS]
    elif args.native:
        folder, flags = f"release-native{gcc}", ["-DNATIVE=ON"]
        engines = [("native", f"{folder}{pgo}/basilisk{EXE}", f"native{gcc}-pgo")]
    else:
        tier = "arm64" if ARM64 else "pext"
        folder = f"release-{tier}{gcc}"
        flags = ["-DPORTABLE_BUILD=ON", *([] if ARM64 else ["-DUSE_PEXT=ON"])]
        flags += [f"-D{name}={'ON' if name in KINDS[args.kind] else 'OFF'}"
                  for name in ("TUNE", "DIAGNOSTIC", "PROFILE_SYMBOLS")]
        flags += [f"-DBASILISK_PGO_ARM_OPTION={option}", f"-DBASILISK_PGO_ARM_STATE={state or 'OFF'}"]
        flags += [f"-D{option}={state}"] if option else []
        kind = "" if args.kind == "release" else f"-{args.kind}"
        engines = [(tier, f"{folder}{pgo}/basilisk{EXE}", f"{tier}{kind}{gcc}-pgo")]
    configure = ["cmake", "--fresh", "--preset", preset, "-B", f"build/{folder}",
                 f"-DCOMP={'gcc' if args.gcc else 'clang'}", "-DTEXEL=OFF", *flags]
    build = ["cmake", "--build", f"build/{folder}", "--target", target]

    started, environment = time.time(), {**os.environ, "CXXFLAGS": args.cxx_flags}
    if subprocess.run(configure, cwd=source, env=environment).returncode:
        raise Refused("cmake could not configure the build")
    if option and cached(source / "build" / folder, option) != state:
        raise Refused(f"{option} is no option of this source: cmake did not set it to {state}")
    if subprocess.run(build, cwd=source, env=environment).returncode:
        raise Refused(f"the {target} build failed")
    compiler = output(cached(source / "build" / folder, "CMAKE_CXX_COMPILER"), "--version", cwd=source).splitlines()[0]
    if not args.gcc:
        warn_of_drift(source, compiler)

    args.out.mkdir(parents=True, exist_ok=True)
    for tier, built, name in engines:
        built = source / "build" / built
        if not built.is_file() or built.stat().st_mtime < started - 1:
            raise Refused(f"{built} is not from this build")
        engine = args.out / f"basilisk-{args.suffix}-{name}{EXE}"
        shutil.copy2(built, engine)
        nodes = bench(engine)
        check_options(args.kind, ask(engine, "uci\nquit\n"))
        sidecar = {
            "schema_version": 3, "engine": engine.name, "binary_sha256": sha256(engine),
            "tier": tier, "pgo": True, "kind": args.kind,
            "arm": {"option": option, "state": state} if option else None,
            "build_command": f"{subprocess.list2cmdline(configure)}; {subprocess.list2cmdline(build)}",
            "cxx_flags": args.cxx_flags or None,
            "git_sha": output("git", "rev-parse", "HEAD", cwd=source),
            "git_tree": output("git", "rev-parse", "HEAD^{tree}", cwd=source),
            "git_dirty": bool(output("git", "status", "--porcelain", cwd=source)),
            "compiler": compiler, "verification": "bench", "bench_depth": 13, "bench_nodes": nodes,
            "built_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        sidecar_path(engine).write_text(json.dumps(sidecar, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(f"{engine}: bench {nodes}{', FROM UNCOMMITTED CHANGES' if sidecar['git_dirty'] else ''}")
    return 0


if __name__ == "__main__":
    run_tool(main)
