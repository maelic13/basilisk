#!/usr/bin/env python3
"""Keep the engine's source free of words that say nothing about the code.

    python tools/diag/check_comments.py [--against <clone>@<revision>]

The rule is `agents/implementation.md`, *Names and comments*. Every tracked text
file under `SCOPE` is read, and the check fails on:

1. another engine's name, anywhere in the file;
2. in a comment, a plan step, a ledger entry, a document or a person: the
   reason stands in the sentence or it is not given;
3. in a comment, wording that says where code came from or what it used to be
   ("the donor's form", "as the reference does"), in place of what it does;
4. in a comment, a source file that does not exist.

`--against` also lists the comments that share a run of words with another
project's tree, and fails from MAX_RUN of them. It needs that clone, so it is
run by hand after work with another engine's source open.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCOPE = ("src", "tests", "cmake", "CMakeLists.txt", "CMakePresets.json", ".github")
C_LIKE = {".cpp", ".h", ".c", ".in"}
HASH = {".py", ".cmake", ".yml", ".txt", ".tsv", ".epd", ".fen"}
WHOLE = {".md"}

ENGINES = re.compile(
    r"(?<![A-Za-z])(stockfish|rarog|manta|reckless|triumviratus|ethereal|berserk|komodo|dragon|houdini|rybka|"
    r"crafty|fruit|glaurung|critter|koivisto|weiss|lynx|clockwork|sirius|obsidian|viridithas|leela|lc0|"
    r"rofchade|pesto|whitebox|beast|fishtest|sf_?1[0-9])(?![a-z])", re.I)
PLACES = re.compile(
    r"\b(?:BAS|RAR|ADR)-[A-Z]?\d+|(?<![\w.])(?:[A-H]|E2)\.\d+(?:\.\d+)*\b|\b[Pp]hase (?:[A-H]|E2)\b|\bCluster \d|\b[Ss]tep \d|"
    r"\b(?:GUIDE|EXPERIMENTS|PROCESS|HISTORY|AGENTS|PLAN|DESIGN)\b|\bmaintainer|\b(?:docs|analysis|agents)/")
ORIGIN = re.compile(
    r"\bdonor|\bthe port\b|\bported\b|\breference(?:'s)? (?:search|engine|build|evaluation|form|clear)\b|"
    r"\bthe reference's\b|\bclassical form|\brebuilt evaluation|\b(?:other|another|top|strong|sibling) engine|\bused to be\b|"
    r"\buser decision\b|\b(?-i:SF)\b", re.I)
NAMED = re.compile(r"(?<![\w./-])[\w./-]*\w\.(?:cpp|h|py|cmake|epd|tsv)\b")

WORDS, MAX_RUN = 6, 9

C_TOKEN = re.compile(
    r'R"(?P<d>\w*)\(.*?\)(?P=d)"|"(?:\\.|[^"\\\n])*"|(?<!\w)\'(?:\\.|[^\'\\\n])+\'|'
    r'(?P<comment>//[^\n]*|/\*.*?\*/)', re.S)


def git(repository, *arguments: str) -> str:
    done = subprocess.run(["git", "-C", str(repository), *arguments], capture_output=True, check=True)
    return done.stdout.decode("utf-8", "replace")


def comment_lines(name: str, text: str) -> dict[int, str]:
    """The comment on each line, by line number."""
    path, out = pathlib.PurePosixPath(name), {}
    suffix = ".h" if path.name.endswith((".h.in", ".cpp.in")) else path.suffix
    if suffix in C_LIKE:
        for m in C_TOKEN.finditer(text):
            if m["comment"]:
                first = text.count("\n", 0, m.start()) + 1
                for k, line in enumerate(m["comment"].split("\n")):
                    out[first + k] = out.get(first + k, "") + " " + line
    else:
        for number, line in enumerate(text.splitlines(), 1):
            if suffix in WHOLE:
                out[number] = line
            elif suffix == ".py" and re.match(r'\s*(?:[rf]?"""|#)', line) or "#" in line and suffix in HASH:
                out[number] = line[line.index("#"):] if "#" in line else line
    return out


def check_text(name: str, text: str, files: set[str]) -> list[str]:
    names = {pathlib.PurePosixPath(f).name for f in files}
    problems = [(n, "names another engine", m[0])
                for n, line in enumerate(text.splitlines(), 1) for m in ENGINES.finditer(line)]
    for number, comment in comment_lines(name, text).items():
        problems += [(number, "cites a plan, a document or a person", m[0]) for m in PLACES.finditer(comment)]
        problems += [(number, "says where code came from", m[0]) for m in ORIGIN.finditer(comment)]
        problems += [(number, "names a file that does not exist", m) for m in NAMED.findall(comment)
                     if pathlib.PurePosixPath(m).name not in names]
    return [f"{name}:{number}: {why}: {what}" for number, why, what in sorted(problems)]


def blocks(text: str):
    """(line, words) of each comment block of a C++ or Rust file."""
    run, start = [], 0
    for number, line in enumerate(text.splitlines() + [""], 1):
        if whole := re.match(r"\s*//[/!]?(.*)", line):
            start = start if run else number
            run.append(whole[1])
            continue
        if run:
            yield start, re.findall(r"[a-z0-9]+", " ".join(run).lower())
            run = []
        if trailing := re.search(r"(?<![:\"'])//[/!]?\s(.*)$", line):
            yield number, re.findall(r"[a-z0-9]+", trailing[1].lower())


def shared_runs(ours: dict[str, str], theirs: list[str]) -> list[tuple[int, str]]:
    known = {tuple(words[i:i + WORDS]) for text in theirs for _, words in blocks(text)
             for i in range(len(words) - WORDS + 1)}
    found = []
    for name, text in ours.items():
        for line, words in blocks(text):
            i = 0
            while i <= len(words) - WORDS:
                j = i
                while tuple(words[j:j + WORDS]) in known:
                    j += 1
                if j > i:
                    found.append((j - i + WORDS - 1, f"{name}:{line}: {' '.join(words[i:j + WORDS - 1])}"))
                i = max(j, i + 1)
    return sorted(found, reverse=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--against", metavar="CLONE@REVISION")
    args = parser.parse_args(argv)

    files = set(git(ROOT, "ls-files").splitlines())
    texts = {name: (ROOT / name).read_text(encoding="utf-8") for name in git(ROOT, "ls-files", *SCOPE).splitlines()
             if pathlib.PurePosixPath(name).suffix in C_LIKE | HASH | WHOLE | {".json"} and (ROOT / name).is_file()}
    problems = [p for name, text in texts.items() for p in check_text(name, text, files)]

    if args.against:
        clone, revision = args.against.rsplit("@", 1)
        theirs = [git(clone, "show", f"{revision}:{path}")
                  for path in git(clone, "ls-tree", "-r", "--name-only", revision).splitlines()
                  if re.search(r"\.(cpp|cc|c|h|hpp|rs)$", path)]
        for length, where in shared_runs({n: t for n, t in texts.items() if n.endswith((".cpp", ".h"))}, theirs):
            print(f"  {length} words shared: {where}")
            if length >= MAX_RUN:
                problems.append(f"{where} ({length} words, shared with {args.against})")

    for problem in problems:
        print(problem, file=sys.stderr)
    print(f"{len(texts)} source files: {len(problems) or 'no'} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
