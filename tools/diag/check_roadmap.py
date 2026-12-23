#!/usr/bin/env python3
"""Fail on roadmap drift; regenerate GUIDE's step list from PLAN.

docs/PLAN.md is the only place a step is written. Each leaf's first line is its
identifier, capability tag and a short title; the detail follows on indented
lines. GUIDE.md's step list, next step and held steps are rendered from PLAN
between two markers: `--write-guide` rewrites them, and the plain check fails
when they are stale.
"""

from __future__ import annotations

import hashlib
import re
import sys
import tempfile
from pathlib import Path

# Leaf identifiers are either lettered (`A.1`, `B.2.0.1`, the current roadmap)
# or numeric (`6.6.a`, the retired roadmaps kept under docs/archive/). A phase put
# between two others takes a digit: `E2.1` comes after every `E` and before `F`.
ITEM = re.compile(
    r"^\s*- \[(?P<state>[ x])\] \*\*(?P<id>(?:[A-Z]\d?|\d+)(?:\.\d+)*(?:\.[a-z])?)\*\*\s+"
    r"(?P<rest>.*)$"
)
# A leaf that was completed and later invalidated is reopened deliberately, and
# then sits BEFORE work that is already finished. That is a legitimate state --
# a measurement defect can invalidate an early step after later ones closed --
# but it must be declared, so that an accidental un-tick still fails the order
# check. Marked items are exempt from ordering only, never from being open.
REOPENED = "(REOPENED)"
# A leaf that depends on nothing before it may land at any point before its
# stated deadline (a tooling flow, a guard test). It must be declared for the
# same reason as a reopened leaf: ordering is the default, and an undeclared
# out-of-order tick is still an error.
ANY_TIME = "(ANY TIME)"
# A phase that gains new leaves after a later phase has closed work is declared
# extended in its heading. While it has open leaves, ordering is checked within
# it only, and its first open leaf is the next step; the later phase's closed
# leaves were finished before the extension, and an undeclared un-tick or
# out-of-order tick inside the phase still fails.
EXTENDED = "(EXTENDED)"
CAPABILITY = re.compile(r"`\[(R3|R2|I2|I1|M|V)\]`")
LEGACY_CAPABILITY = re.compile(
    r"`\[(?:Astra|Fable|Sol|Terra|Sonnet)/(?:M|H|XH)\]`"
)
STATE_FIELD = re.compile(
    r"(?:\*\*)?State(?:\s*/\s*class)?\s*:(?:\*\*)?\s*`?([A-Z_]+)"
)
VALID_STATES = {
    "RESEARCH",
    "READY_FOR_IMPLEMENTATION",
    "IMPLEMENTED",
    "LOCAL_QUALIFIED",
    "GAME_GATE",
    "CLOSED",
}
EXPERIMENT_DEFINITION = re.compile(
    r"^(?:###\s+|\*\*|\|\s*)(BAS-[A-Z]\d+)(?:\s|\||\*)"
)
EXPERIMENT_ID = re.compile(r"BAS-[A-Z]\d+")
LEDGER_LINK = re.compile(r"\]\(experiments/(BAS-[A-Z]\d+)\.md\)")
LEDGER_PART = re.compile(r"^<!-- part \d+ of \d+")
RETRY_MAP_HEADING = "## 9. "
MARKDOWN_LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
REGISTER_HEADING = "active workflow register"
REGISTER_ROW = re.compile(
    r"^\|\s*(?P<id>[A-Z]\d?(?:\.\d+)+)\s*\|\s*`?(?P<state>[A-Z_]+)`?\s*\|"
    r"\s*`?(?P<cls>R3|R2|I2|I1|M|V)`?\s*\|"
)
FINGERPRINT = re.compile(r"\*\*(\d{1,3}(?:,\d{3})+)\*\*")
GUIDE_FINGERPRINT_ROW = "| Bench fingerprint |"
# Each document that restates the current fingerprint does it on one line
# containing this anchor, so a stale copy cannot hide behind a line wrap.
FINGERPRINT_ANCHORS = (
    ("docs/DESIGN.md", "Bench signature"),
    ("agents/implementation.md", "currently **"),
)
# The changelog states a new fingerprint as "the `bench` fingerprint is now
# **N**", wrapped anywhere. A release section is "## [x.y.z]"; the section
# being written is "## [Unreleased]".
CHANGELOG_FINGERPRINT = re.compile(
    r"`bench`\s+fingerprint\s+is\s+now\s+\*\*(\d{1,3}(?:,\d{3})+)\*\*"
)
CHANGELOG_SECTION = re.compile(r"^## \[([^\]]+)\]", re.M)
# A title is the step's name in GUIDE's overview, not its description.
TITLE_MAX = 64
PHASE_HEADING = re.compile(r"^## (Phase [A-Z]\d?\b.*)$")
# A phase's closed steps moved to the archive leave a summary paragraph that
# links the archive file; GUIDE shows it where the steps were.
ARCHIVE_SUMMARY_LINK = "](archive/PLAN-closed-"
# PLAN's relative links, rewritten for GUIDE at the repository root.
RELATIVE_LINK = re.compile(r"\]\((?!https?:|#|/)([^)]+)\)")
MAPPING_ROW = re.compile(r"^\|\s*`(R3|R2|I2|I1|M|V)`\s*\|[^|]*\|\s*(?P<model>[^|]+?)\s*\|\s*$")
GENERATED_BEGIN = (
    "<!-- BEGIN GENERATED FROM docs/PLAN.md by `python tools/diag/check_roadmap.py "
    "--write-guide`; edit PLAN, not this block -->"
)
GENERATED_END = "<!-- END GENERATED -->"


class Checklist:
    def __init__(self) -> None:
        self.items: dict[str, bool] = {}
        self.reopened: set[str] = set()
        self.any_time: set[str] = set()
        self.extended_phases: set[str] = set()
        self.capabilities: dict[str, str] = {}

    @property
    def parents(self) -> set[str]:
        return {
            key for key in self.items
            if any(other.startswith(key + ".") for other in self.items)
        }


def checklist(path: Path) -> Checklist:
    result = Checklist()
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        heading = PHASE_HEADING.match(line)
        if heading and EXTENDED in line:
            result.extended_phases.add(heading.group(1).split()[1])
        match = ITEM.match(line)
        if not match:
            continue
        key = match.group("id")
        if key in result.items:
            raise ValueError(f"{path}:{number}: duplicate checklist id {key}")
        done = match.group("state") == "x"
        result.items[key] = done
        rest = match.group("rest")
        if REOPENED in rest:
            if done:
                raise ValueError(
                    f"{path}:{number}: {key} is marked {REOPENED} but ticked"
                )
            result.reopened.add(key)
        if ANY_TIME in rest:
            result.any_time.add(key)
        tags = CAPABILITY.findall(rest)
        if len(tags) > 1:
            raise ValueError(f"{path}:{number}: multiple capability tags on {key}")
        if tags:
            result.capabilities[key] = tags[0]
        if not done and LEGACY_CAPABILITY.search(rest):
            raise ValueError(f"{path}:{number}: legacy model tag on open item {key}")

    parents = result.parents
    for key, done in result.items.items():
        if not done and key not in parents and key not in result.capabilities:
            raise ValueError(f"{path}: open leaf {key} lacks a valid capability tag")
    return result


def validate_state_fields(paths: list[Path]) -> None:
    for path in paths:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            match = STATE_FIELD.search(line)
            if match and match.group(1) not in VALID_STATES:
                raise ValueError(
                    f"{path}:{number}: invalid workflow state {match.group(1)}"
                )


def validate_titles(path: Path) -> None:
    """A leaf's first line carries only its tag, title and ordering markers."""
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        match = ITEM.match(line)
        if not match:
            continue
        title = CAPABILITY.sub("", match.group("rest"))
        for marker in (REOPENED, ANY_TIME):
            title = title.replace(marker, "")
        title = title.strip()
        if not title:
            raise ValueError(f"{path}:{number}: {match.group('id')} has no title")
        if len(title) > TITLE_MAX:
            raise ValueError(
                f"{path}:{number}: {match.group('id')} title is {len(title)} characters "
                f"(max {TITLE_MAX}); move the detail to the indented lines below it"
            )


def model_mapping(guide_text: str) -> dict[str, str]:
    mapping = {}
    for line in guide_text.splitlines():
        match = MAPPING_ROW.match(line)
        if match:
            mapping[match.group(1)] = match.group("model")
    return mapping


def render_guide_block(plan_path: Path, plan: Checklist, mapping: dict[str, str]) -> str:
    """GUIDE's generated block: the next step, held steps and every step by phase."""
    titles: dict[str, str] = {}
    board: list[str] = []
    phase = None
    paragraph: list[str] = []

    def end_paragraph() -> None:
        if phase is not None and any(ARCHIVE_SUMMARY_LINK in part for part in paragraph):
            board.extend(RELATIVE_LINK.sub(r"](docs/\1)", part) for part in paragraph)
            board.append("")
        paragraph.clear()

    for number, line in enumerate(plan_path.read_text(encoding="utf-8").splitlines(), 1):
        heading = PHASE_HEADING.match(line)
        if heading or not line.strip() or line.startswith(("#", "-", "|", " ")):
            end_paragraph()
        else:
            paragraph.append(line.rstrip())
        if heading:
            phase = heading.group(1)
            board += ([] if board and board[-1] == "" else [""]) + [f"### {phase}", ""]
            continue
        match = ITEM.match(line)
        if not match:
            continue
        if phase is None:
            raise ValueError(f"{plan_path}:{number}: step {match.group('id')} outside a phase")
        titles[match.group("id")] = match.group("rest")
        board.append(line.rstrip())

    end_paragraph()

    def describe(key: str) -> str:
        model = mapping.get(plan.capabilities.get(key, ""))
        return f"**{key}** {titles[key]}" + (f" — {model}" if model else "")

    ordered_open = ordered_open_leaves(plan)
    parents = plan.parents
    out = [GENERATED_BEGIN, ""]
    out.append("**Next step:** " + (describe(ordered_open[0]) if ordered_open else "none"))
    held = sorted(
        (key for key in plan.any_time if not plan.items[key] and key not in parents),
        key=sort_key,
    )
    reopened = sorted(plan.reopened, key=sort_key)
    if reopened:
        out += ["", "**Reopened, needing rework:**", ""]
        out += [f"- {describe(key)}" for key in reopened]
    if held:
        out += ["", "**Held `(ANY TIME)` steps**, done between steps when asked:", ""]
        out += [f"- {describe(key)}" for key in held]
    out += board
    out += ["", GENERATED_END]
    return "\n".join(out)


def split_guide(guide_text: str) -> tuple[str, str, str]:
    begin = guide_text.find(GENERATED_BEGIN)
    end = guide_text.find(GENERATED_END)
    if begin < 0 or end < begin or guide_text.count(GENERATED_BEGIN) != 1:
        raise ValueError("GUIDE.md lacks exactly one generated block between its markers")
    end += len(GENERATED_END)
    return guide_text[:begin], guide_text[begin:end], guide_text[end:]


def validate_guide(guide_path: Path, rendered: str) -> None:
    text = guide_path.read_text(encoding="utf-8")
    _, block, _ = split_guide(text)
    if block.replace("\r\n", "\n") != rendered:
        raise ValueError(
            "GUIDE.md's generated block is stale; run "
            "`python tools/diag/check_roadmap.py --write-guide`"
        )


def write_guide(guide_path: Path, rendered: str) -> None:
    raw = guide_path.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in raw else "\n"
    head, _, tail = split_guide(raw.replace("\r\n", "\n"))
    text = head + rendered + tail
    guide_path.write_bytes(text.replace("\n", newline).encode("utf-8"))


def validate_ledger(index: Path, entries: Path) -> int:
    """The ledger index and its entry files agree; returns the number of entries.

    Each `entries/<ID>.md` is headed `# <ID>` and is linked from the index once
    per part it holds (`<!-- part n of m ... -->`, one part when unmarked). No
    entry is written inline above the retry map (section 9).
    """
    links: dict[str, int] = {}
    retry_map = False
    for number, line in enumerate(index.read_text(encoding="utf-8").splitlines(), 1):
        retry_map = retry_map or line.startswith(RETRY_MAP_HEADING)
        if not retry_map and EXPERIMENT_DEFINITION.match(line):
            raise ValueError(f"{index}:{number}: an entry written inline; it belongs in "
                             f"{entries.name}/<ID>.md with an index line")
        for key in LEDGER_LINK.findall(line):
            links[key] = links.get(key, 0) + 1
    files = sorted(entries.glob("*.md"))
    for path in files:
        key = path.stem
        if not EXPERIMENT_ID.fullmatch(key):
            raise ValueError(f"{path}: an entry file must be named by its experiment ID")
        lines = path.read_text(encoding="utf-8").splitlines()
        if not lines or not (lines[0] == f"# {key}" or lines[0].startswith(f"# {key} ")):
            raise ValueError(f"{path}: the heading does not name {key}")
        parts = max(1, sum(1 for line in lines if LEDGER_PART.match(line)))
        if links.get(key, 0) == 0:
            raise ValueError(f"{path}: no index line in {index.name} links it")
        if links[key] != parts:
            raise ValueError(f"{index.name} links {key} {links[key]} times; its file "
                             f"holds {parts} part(s)")
    missing = sorted(set(links) - {path.stem for path in files})
    if missing:
        raise ValueError(f"{index.name} links entries with no file: {', '.join(missing)}")
    return len(files)


# An index line and its entry agree on whether the experiment has a result.
# Free-text dispositions cannot be compared word for word, but their state can:
# a verdict word anywhere means closed, and a text that opens with a
# registration word and has no verdict is open.
CLOSED_STATE = re.compile(
    r"\b(VOID|COMPLETED?|ACCEPTED|REJECTED|PASSED|FAILED|NO_CHANGE|NOT_WORTH_PURSUING|"
    r"STOPPED|WITHDRAWN|CLOSED|SUPERSEDED|H0|H1)\b", re.IGNORECASE)
OPEN_STATE = re.compile(r"^\W*(registered|prepared|not (?:yet )?run|maintainer-run|pending)\b",
                        re.IGNORECASE)
ENTRY_DISPOSITION_LINE = re.compile(r"^\s*-\s+\**Disposition\**:?\**\s*(.+)$", re.MULTILINE)
ENTRY_DISPOSITION_FIELD = re.compile(
    r"^\|\s*(?:Disposition|Result / disposition|Result)\s*\|\s*(.+?)\s*\|\s*$", re.MULTILINE)


def disposition_state(text: str) -> str | None:
    if CLOSED_STATE.search(text):
        return "closed"
    if OPEN_STATE.search(text):
        return "open"
    return None


def validate_dispositions(index: Path, entries: Path) -> int:
    """Each single-part entry and its index line agree on open or closed;
    returns the number compared. An entry with no disposition field, or a
    text that states neither, is not compared."""
    rows: dict[str, list[str]] = {}
    for line in index.read_text(encoding="utf-8").splitlines():
        for key in LEDGER_LINK.findall(line):
            if line.startswith("|"):
                text = [cell.strip() for cell in line.strip().strip("|").split("|")][-1]
            else:
                text = line.rsplit(" — ", 1)[-1].strip()
            rows.setdefault(key, []).append(text)
    compared = 0
    disagreeing = []
    for path in sorted(entries.glob("*.md")):
        if len(rows.get(path.stem, [])) != 1:
            continue
        body = path.read_text(encoding="utf-8")
        lines = ENTRY_DISPOSITION_LINE.findall(body)
        fields = ENTRY_DISPOSITION_FIELD.findall(body)
        entry_text = lines[-1] if lines else (fields[-1] if fields else None)
        if entry_text is None:
            continue
        entry_state, index_state = disposition_state(entry_text), disposition_state(rows[path.stem][0])
        if entry_state is None or index_state is None:
            continue
        compared += 1
        if entry_state != index_state:
            disagreeing.append(f"{path.stem} (index {index_state}, entry {entry_state})")
    if disagreeing:
        raise ValueError(f"{index.name} disagrees with its entries on whether these have a result: "
                         + ", ".join(disagreeing))
    return compared


def validate_local_links(paths: list[Path]) -> None:
    for path in paths:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for raw_target in MARKDOWN_LINK.findall(line):
                target = raw_target.strip().strip("<>").split("#", 1)[0]
                if not target or "://" in target or target.startswith(("mailto:", "#")):
                    continue
                if not (path.parent / target).resolve().exists():
                    raise ValueError(f"{path}:{number}: broken local link {raw_target}")


def sort_key(identifier: str) -> tuple[tuple[int, int, int], ...]:
    parts = []
    for part in identifier.split("."):
        parts.append((0, int(part), 0) if part.isdigit() else (1, ord(part[0]), int(part[1:] or 0)))
    return tuple(parts)


def validate_parents(plan: Checklist) -> None:
    for parent in sorted(plan.parents, key=sort_key):
        descendants = [
            done for key, done in plan.items.items() if key.startswith(parent + ".")
        ]
        expected = all(descendants)
        if plan.items[parent] != expected:
            state = "complete" if expected else "open"
            raise ValueError(f"parent {parent} must be {state} to match its substeps")


def ordered_open_leaves(plan: Checklist) -> list[str]:
    parents = plan.parents
    return sorted(
        (
            key for key, done in plan.items.items()
            if not done and key not in parents
            and key not in plan.reopened and key not in plan.any_time
        ),
        key=sort_key,
    )


def validate_order(plan: Checklist) -> None:
    parents = plan.parents
    complete = [
        key for key, done in plan.items.items()
        if done and key not in parents and key not in plan.any_time
    ]
    ordered_open = ordered_open_leaves(plan)
    if ordered_open and ordered_open[0].split(".")[0] in plan.extended_phases:
        phase = ordered_open[0].split(".")[0]
        complete = [key for key in complete if key.split(".")[0] == phase]
    if complete and ordered_open:
        last_done = max(complete, key=sort_key)
        first_open = ordered_open[0]
        if sort_key(last_done) > sort_key(first_open):
            raise ValueError(f"completed {last_done} sorts after open {first_open}")


def register_rows(path: Path) -> dict[str, tuple[str, str, int]]:
    rows: dict[str, tuple[str, str, int]] = {}
    in_register = False
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("#"):
            in_register = REGISTER_HEADING in line.lower()
            continue
        if not in_register:
            continue
        match = REGISTER_ROW.match(line)
        if not match:
            continue
        key = match.group("id")
        if key in rows:
            raise ValueError(f"{path}:{number}: duplicate register row {key}")
        rows[key] = (match.group("state"), match.group("cls"), number)
    return rows


def validate_register(plan: Checklist, rows: dict[str, tuple[str, str, int]]) -> None:
    """Register rows name open leaves; the current phase's open leaves all have one."""
    parents = plan.parents
    for key, (state, cls, number) in rows.items():
        where = f"docs/PLAN.md:{number}"
        if state not in VALID_STATES:
            raise ValueError(f"{where}: invalid workflow state {state} for {key}")
        if key not in plan.items:
            raise ValueError(f"{where}: register row {key} names no checklist item")
        if plan.items[key]:
            raise ValueError(f"{where}: register row {key} is for a completed item")
        if key in parents:
            raise ValueError(f"{where}: register row {key} names a parent, not a leaf")
        if plan.capabilities.get(key) != cls:
            raise ValueError(
                f"{where}: register class {cls} for {key} disagrees with its tag "
                f"{plan.capabilities.get(key)}"
            )
    ordered_open = ordered_open_leaves(plan)
    if not ordered_open:
        return
    phase = ordered_open[0].split(".")[0]
    missing = sorted(
        (
            key for key, done in plan.items.items()
            if not done and key not in parents and key.split(".")[0] == phase
            and key not in rows
        ),
        key=sort_key,
    )
    if missing:
        raise ValueError(
            f"open leaves of current phase {phase} lack register rows: "
            + ", ".join(missing)
        )


def validate_fingerprint(root: Path) -> str:
    declared = None
    for line in (root / "GUIDE.md").read_text(encoding="utf-8").splitlines():
        if line.startswith(GUIDE_FINGERPRINT_ROW):
            match = FINGERPRINT.search(line)
            if match:
                declared = match.group(1)
            break
    if declared is None:
        raise ValueError("GUIDE.md checkpoint declares no bold bench fingerprint")
    for name, anchor in FINGERPRINT_ANCHORS:
        lines = [
            line for line in (root / name).read_text(encoding="utf-8").splitlines()
            if anchor in line
        ]
        if not lines:
            raise ValueError(f"{name}: no line contains the fingerprint anchor {anchor!r}")
        for line in lines:
            if declared not in FINGERPRINT.findall(line):
                raise ValueError(
                    f"{name}: the {anchor!r} line does not state GUIDE's fingerprint "
                    f"{declared}"
                )
    return declared


def validate_changelog(root: Path, declared: str) -> None:
    """[Unreleased] states GUIDE's fingerprint whenever it moved since the last release.

    The newest release section that states a fingerprint is the released one.
    If GUIDE declares another, a user-visible change has not been written up:
    [Unreleased] must say the fingerprint is now GUIDE's. Every fingerprint
    [Unreleased] states must be GUIDE's, so a stale entry fails too.
    """
    text = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    sections = list(CHANGELOG_SECTION.finditer(text))
    unreleased = None
    released = None
    for i, match in enumerate(sections):
        end = sections[i + 1].start() if i + 1 < len(sections) else len(text)
        body = text[match.end():end]
        if match.group(1) == "Unreleased":
            unreleased = body
        elif released is None:
            stated = CHANGELOG_FINGERPRINT.findall(body)
            if stated:
                released = stated[0]
    if unreleased is None:
        raise ValueError("CHANGELOG.md has no [Unreleased] section")
    stated = CHANGELOG_FINGERPRINT.findall(unreleased)
    stale = sorted(set(stated) - {declared})
    if stale:
        raise ValueError(
            f"CHANGELOG.md [Unreleased] states the fingerprint {', '.join(stale)}; "
            f"GUIDE declares {declared}"
        )
    if declared != released and declared not in stated:
        raise ValueError(
            f"CHANGELOG.md [Unreleased] does not say the `bench` fingerprint is now "
            f"**{declared}** (the last release states {released or 'none'}): a change "
            f"that moves the fingerprint is user-visible and needs its entry"
        )


def validate_reference_manifests(root: Path) -> int:
    """Each docs/reference/<name>.sha256 lists exactly the files of <name>/, unchanged."""
    reference = root / "docs" / "reference"
    count = 0
    for manifest in sorted(reference.glob("*.sha256")):
        snapshot = manifest.with_suffix("")
        listed: dict[str, str] = {}
        for number, line in enumerate(manifest.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            digest, _, rel = line.partition("  ")
            if len(digest) != 64 or not rel:
                raise ValueError(f"{manifest}:{number}: malformed manifest line")
            listed[rel] = digest
        present = {
            path.relative_to(snapshot).as_posix()
            for path in snapshot.rglob("*") if path.is_file()
        }
        if present != set(listed):
            unlisted = sorted(present - set(listed))[:5]
            absent = sorted(set(listed) - present)[:5]
            raise ValueError(
                f"{snapshot}: files differ from {manifest.name}: "
                f"unlisted {unlisted}, absent {absent}"
            )
        for rel, digest in listed.items():
            if hashlib.sha256((snapshot / rel).read_bytes()).hexdigest() != digest:
                raise ValueError(f"{snapshot / rel}: changed since its snapshot manifest")
        count += len(listed)
    return count


def expect_failure(label: str, action) -> None:
    try:
        action()
    except ValueError:
        return
    raise AssertionError(f"{label} was accepted")


def self_test() -> None:
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        valid = "- [ ] **1.0** Parent\n  - [ ] **1.0.a** `[R2]` Leaf\n"
        (root / "PLAN.md").write_text(valid, encoding="utf-8")
        checklist(root / "PLAN.md")

        (root / "PLAN.md").write_text(valid.replace("[R2]", "[R4]"), encoding="utf-8")
        expect_failure("malformed capability tag", lambda: checklist(root / "PLAN.md"))

        # GUIDE's step list is rendered from PLAN: a hand edit or a PLAN change
        # without regeneration is stale, and a description is not a title.
        phased = (
            "## Phase A — Reset\n\n"
            "A prose paragraph that stays in PLAN.\n\n"
            "A.0 closed earlier; its text is in\n"
            "[`docs/archive/PLAN-closed-x.md`](archive/PLAN-closed-x.md).\n\n"
            "- [x] **A.1** `[M]` Done\n"
            "- [ ] **A.2** Parent\n"
            "    - [ ] **A.2.1** `[I1]` Open\n"
            "      The detail lives here, never in GUIDE.\n"
        )
        (root / "PLAN.md").write_text(phased, encoding="utf-8")
        plan = checklist(root / "PLAN.md")
        validate_titles(root / "PLAN.md")
        guide_text = (
            "| `I1` | Implementation | Model X — High |\n\n"
            f"{GENERATED_BEGIN}\n{GENERATED_END}\n"
        )
        (root / "GUIDE.md").write_text(guide_text, encoding="utf-8")
        rendered = render_guide_block(root / "PLAN.md", plan, model_mapping(guide_text))
        if "**Next step:** **A.2.1** `[I1]` Open — Model X — High" not in rendered:
            raise AssertionError(f"next step misrendered:\n{rendered}")
        if "The detail lives here" in rendered or "stays in PLAN" in rendered:
            raise AssertionError("PLAN detail leaked into GUIDE")
        summary = ("A.0 closed earlier; its text is in\n"
                   "[`docs/archive/PLAN-closed-x.md`](docs/archive/PLAN-closed-x.md).")
        if summary not in rendered:
            raise AssertionError(f"archive summary not rendered with GUIDE's links:\n{rendered}")
        expect_failure("a stale GUIDE block", lambda: validate_guide(root / "GUIDE.md", rendered))
        write_guide(root / "GUIDE.md", rendered)
        validate_guide(root / "GUIDE.md", rendered)
        (root / "PLAN.md").write_text(phased.replace("[ ] **A.2.1**", "[x] **A.2.1**"), encoding="utf-8")
        regenerated = render_guide_block(root / "PLAN.md", checklist(root / "PLAN.md"), {})
        expect_failure("a PLAN tick not regenerated into GUIDE",
                       lambda: validate_guide(root / "GUIDE.md", regenerated))
        (root / "PLAN.md").write_text(
            phased.replace("`[I1]` Open", "`[I1]` " + "x" * (TITLE_MAX + 1)), encoding="utf-8"
        )
        expect_failure("an over-long title", lambda: validate_titles(root / "PLAN.md"))
        (root / "GUIDE.md").write_text("no markers\n", encoding="utf-8")
        expect_failure("a GUIDE without its generated block",
                       lambda: validate_guide(root / "GUIDE.md", rendered))

        (root / "state.md").write_text("**State:** INVENTED\n", encoding="utf-8")
        expect_failure("invalid workflow state", lambda: validate_state_fields([root / "state.md"]))

        # The ledger: an index plus one file per entry, and every disagreement fails.
        index = root / "EXPERIMENTS.md"
        entries = root / "experiments"
        entries.mkdir()
        good_index = (
            "# Ledger\n\n## 3. Search\n\n"
            "- [BAS-E98](experiments/BAS-E98.md) — one part — REJECTED\n"
            "| [BAS-E99](experiments/BAS-E99.md) | first part | ACCEPTED |\n"
            "- [BAS-E99](experiments/BAS-E99.md) — second part — see entry\n"
            "\n## 9. Open retry map\n\n| BAS-E98 | a retry trigger |\n"
        )
        index.write_text(good_index, encoding="utf-8")
        (entries / "BAS-E98.md").write_text("# BAS-E98\n\n**BAS-E98 — one**\n", encoding="utf-8")
        (entries / "BAS-E99.md").write_text(
            "# BAS-E99\n\n<!-- part 1 of 2: a row -->\n\nx\n\n<!-- part 2 of 2: a block -->\n\ny\n",
            encoding="utf-8",
        )
        if validate_ledger(index, entries) != 2:
            raise AssertionError("ledger entries were not counted")
        index.write_text(good_index + "- [BAS-E97](experiments/BAS-E97.md) — x — y\n",
                         encoding="utf-8")
        expect_failure("an index line without its file", lambda: validate_ledger(index, entries))
        index.write_text(good_index.replace("- [BAS-E98](experiments/BAS-E98.md) — one part — REJECTED\n", ""),
                         encoding="utf-8")
        expect_failure("an entry file without its index line", lambda: validate_ledger(index, entries))
        index.write_text(good_index + "- [BAS-E98](experiments/BAS-E98.md) — again — x\n",
                         encoding="utf-8")
        expect_failure("a duplicate index line", lambda: validate_ledger(index, entries))
        index.write_text(good_index.replace("## 3. Search\n", "## 3. Search\n\n**BAS-E96 — inline**\n"),
                         encoding="utf-8")
        expect_failure("an entry written inline", lambda: validate_ledger(index, entries))
        index.write_text(good_index, encoding="utf-8")
        (entries / "BAS-E98.md").write_text("# BAS-E95\n", encoding="utf-8")
        expect_failure("a heading naming another ID", lambda: validate_ledger(index, entries))
        (entries / "BAS-E98.md").write_text("# BAS-E98\n", encoding="utf-8")
        validate_ledger(index, entries)

        # Dispositions: an index line still "not yet run" for an entry with a
        # verdict is stale, in either form of entry; prose that merely uses an
        # open word is not a state.
        def disposition_case(row: str, entry: str) -> None:
            index.write_text(f"- [BAS-E98](experiments/BAS-E98.md) — one part — {row}\n", encoding="utf-8")
            (entries / "BAS-E98.md").write_text(f"# BAS-E98\n\n{entry}\n", encoding="utf-8")

        disposition_case("REJECTED", "| Disposition | **REJECTED** at the gate. |")
        if validate_dispositions(index, entries) != 1:
            raise AssertionError("an agreeing disposition was not compared")
        disposition_case("Prepared, not yet run.", "| Result / disposition | **Prepared.** Later: **VOID**. |")
        expect_failure("an open index line for a closed entry", lambda: validate_dispositions(index, entries))
        disposition_case("COMPLETE: +3", "- Disposition: registered; maintainer-run.")
        expect_failure("a closed index line for an open entry", lambda: validate_dispositions(index, entries))
        disposition_case("302-88-10", "| Result | 302-88-10, running fewer nodes. |")
        if validate_dispositions(index, entries) != 0:
            raise AssertionError("prose with an open word was read as a state")
        index.write_text(good_index, encoding="utf-8")
        (entries / "BAS-E98.md").write_text("# BAS-E98\n", encoding="utf-8")

        (root / "doc.md").write_text("[missing](nope.md)\n", encoding="utf-8")
        expect_failure("broken local link", lambda: validate_local_links([root / "doc.md"]))

        # Lettered identifiers, the ordering rule and its two declared exemptions.
        lettered = (
            "- [x] **A.1** `[M]` Done\n"
            "- [ ] **A.2** Parent\n"
            "    - [ ] **A.2.1** `[I1]` Open\n"
            "- [ ] **E.3** Parent\n"
            "    - [x] **E.3.1** `[I1]` Early {marker}\n"
            "    - [ ] **E.3.2** `[M]` Late\n"
        )
        (root / "PLAN.md").write_text(lettered.format(marker=ANY_TIME), encoding="utf-8")
        plan = checklist(root / "PLAN.md")
        if set(plan.items) != {"A.1", "A.2", "A.2.1", "E.3", "E.3.1", "E.3.2"}:
            raise AssertionError(f"lettered identifiers misparsed: {sorted(plan.items)}")
        validate_order(plan)
        validate_parents(plan)
        (root / "PLAN.md").write_text(lettered.format(marker=""), encoding="utf-8")
        expect_failure(
            "an undeclared out-of-order completion",
            lambda: validate_order(checklist(root / "PLAN.md")),
        )

        # A phase between two others: read, ordered, registered and shown like any.
        between = (
            "## Phase E — Release\n"
            "- [x] **E.10** `[M]` Closed\n"
            "## Phase E2 — Added between\n"
            "- [ ] **E2.1** `[I1]` Open\n"
            "## Phase F — Later\n"
            "- [ ] **F.0** `[R3]` Later\n"
            "### Active workflow register\n\n"
            "| E2.1 | RESEARCH | I1 |\n"
        )
        (root / "PLAN.md").write_text(between, encoding="utf-8")
        plan = checklist(root / "PLAN.md")
        validate_order(plan)
        validate_register(plan, register_rows(root / "PLAN.md"))
        if ordered_open_leaves(plan) != ["E2.1", "F.0"]:
            raise AssertionError(f"a phase between two others is misordered: {ordered_open_leaves(plan)}")
        if "### Phase E2 — Added between" not in render_guide_block(root / "PLAN.md", plan, {}):
            raise AssertionError("a phase between two others is not shown")
        (root / "PLAN.md").write_text(between.replace("[ ] **F.0**", "[x] **F.0**"), encoding="utf-8")
        expect_failure(
            "a later phase's completion before a phase between two others",
            lambda: validate_order(checklist(root / "PLAN.md")),
        )

        # An extended phase is ordered within itself while it has open leaves.
        extended = (
            "## Phase A — Reset{marker}\n"
            "- [x] **A.1** `[M]` Done\n"
            "- [ ] **A.2** `[I1]` Added later\n"
            "- [{tick}] **A.3** `[I1]` After it\n"
            "## Phase B — Search\n"
            "- [x] **B.1** `[I1]` Closed before the extension\n"
            "- [ ] **B.2** `[I1]` Open\n"
        )
        (root / "PLAN.md").write_text(extended.format(marker=f" {EXTENDED}", tick=" "), encoding="utf-8")
        plan = checklist(root / "PLAN.md")
        validate_order(plan)
        if ordered_open_leaves(plan)[0] != "A.2":
            raise AssertionError("an extended phase's first open leaf is not the next step")
        (root / "PLAN.md").write_text(extended.format(marker="", tick=" "), encoding="utf-8")
        expect_failure(
            "an undeclared extension", lambda: validate_order(checklist(root / "PLAN.md"))
        )
        (root / "PLAN.md").write_text(extended.format(marker=f" {EXTENDED}", tick="x"), encoding="utf-8")
        expect_failure(
            "an out-of-order completion inside an extended phase",
            lambda: validate_order(checklist(root / "PLAN.md")),
        )

        # The register: rows must match the leaf's tag and cover the current phase.
        (root / "PLAN.md").write_text(
            lettered.format(marker=ANY_TIME)
            + "\n### Active workflow register\n\n| Leaf | State | Class |\n|---|---|---|\n"
            + "| A.2.1 | RESEARCH | I1 |\n",
            encoding="utf-8",
        )
        plan = checklist(root / "PLAN.md")
        validate_register(plan, register_rows(root / "PLAN.md"))
        expect_failure(
            "a register class that disagrees with the leaf's tag",
            lambda: validate_register(plan, {"A.2.1": ("RESEARCH", "R3", 1)}),
        )
        expect_failure(
            "a current-phase open leaf without a register row",
            lambda: validate_register(plan, {}),
        )
        expect_failure(
            "a register row for a completed leaf",
            lambda: validate_register(plan, {"A.2.1": ("RESEARCH", "I1", 1), "A.1": ("RESEARCH", "M", 2)}),
        )

        # One declared fingerprint, restated identically where it is restated.
        (root / "GUIDE.md").write_text("| Bench fingerprint | **1,234,567** |\n", encoding="utf-8")
        (root / "docs").mkdir(exist_ok=True)
        (root / "docs" / "DESIGN.md").write_text("- **Bench signature**: **1,234,567**\n", encoding="utf-8")
        (root / "agents").mkdir(exist_ok=True)
        (root / "agents" / "implementation.md").write_text(
            "(currently **1,234,567**)\n", encoding="utf-8")
        validate_fingerprint(root)
        (root / "docs" / "DESIGN.md").write_text("- **Bench signature**: **7,654,321**\n", encoding="utf-8")
        expect_failure("a stale restated fingerprint", lambda: validate_fingerprint(root))

        # The changelog states a moved fingerprint, wrapped or not, and no other.
        release = "## [1.0.0] - 2026-01-01\n\nThe `bench` fingerprint is now\n**7,654,321**.\n"

        def changelog(unreleased: str) -> None:
            (root / "CHANGELOG.md").write_text(
                "# Changelog\n\n## [Unreleased]\n\n" + unreleased + "\n---\n\n" + release,
                encoding="utf-8")

        changelog("- A change. The `bench`\n  fingerprint is now **1,234,567**.\n")
        validate_changelog(root, "1,234,567")
        changelog("- A change that moves nothing.\n")
        validate_changelog(root, "7,654,321")
        expect_failure("a moved fingerprint without its entry",
                       lambda: validate_changelog(root, "1,234,567"))
        changelog("- A change. The `bench` fingerprint is now **5,555,555**.\n")
        expect_failure("a stale fingerprint in [Unreleased]",
                       lambda: validate_changelog(root, "1,234,567"))
        (root / "CHANGELOG.md").write_text(release, encoding="utf-8")
        expect_failure("a changelog without [Unreleased]",
                       lambda: validate_changelog(root, "7,654,321"))

        # A reference snapshot verifies against its manifest, and nothing else does.
        snapshot = root / "docs" / "reference" / "donor"
        snapshot.mkdir(parents=True)
        (snapshot / "a.md").write_bytes(b"verbatim\n")
        digest = hashlib.sha256(b"verbatim\n").hexdigest()
        (root / "docs" / "reference" / "donor.sha256").write_text(f"{digest}  a.md\n", encoding="utf-8")
        if validate_reference_manifests(root) != 1:
            raise AssertionError("reference manifest was not read")
        (snapshot / "a.md").write_bytes(b"edited\n")
        expect_failure("an edited reference snapshot", lambda: validate_reference_manifests(root))
        (snapshot / "a.md").write_bytes(b"verbatim\n")
        (snapshot / "extra.md").write_bytes(b"x\n")
        expect_failure("an unlisted file in a reference snapshot", lambda: validate_reference_manifests(root))
    print("roadmap checker self-test: known-bad inputs rejected")


def main() -> int:
    if "--self-test" in sys.argv[1:]:
        self_test()
        return 0

    root = Path(__file__).resolve().parents[2]
    docs = root / "docs"
    try:
        plan = checklist(docs / "PLAN.md")
        validate_titles(docs / "PLAN.md")
        guide_path = root / "GUIDE.md"
        rendered = render_guide_block(
            docs / "PLAN.md", plan, model_mapping(guide_path.read_text(encoding="utf-8"))
        )
        if "--write-guide" in sys.argv[1:]:
            write_guide(guide_path, rendered)
        validate_guide(guide_path, rendered)

        process_docs = [
            root / "AGENTS.md",
            *sorted((root / "agents").glob("*.md")),
            root / "GUIDE.md",
            docs / "PLAN.md",
            docs / "PROCESS.md",
            docs / "EXPERIMENTS.md",
            docs / "DESIGN.md",
            docs / "HISTORY.md",
            root / "analysis" / "README.md",
            root / "docs" / "reference" / "README.md",
        ]
        missing = [str(path.relative_to(root)) for path in process_docs if not path.exists()]
        if missing:
            raise ValueError("documents the checker reads are missing: " + ", ".join(missing))
        ledger_entries = validate_ledger(docs / "EXPERIMENTS.md", docs / "experiments")
        validate_dispositions(docs / "EXPERIMENTS.md", docs / "experiments")
        process_docs += sorted((docs / "experiments").glob("*.md"))
        validate_state_fields(process_docs)
        validate_local_links(process_docs)

        validate_parents(plan)
        validate_order(plan)
        validate_register(plan, register_rows(docs / "PLAN.md"))
        fingerprint = validate_fingerprint(root)
        validate_changelog(root, fingerprint)
        reference_files = validate_reference_manifests(root)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1

    if plan.reopened:
        print(
            "REOPENED and needing rework: "
            + ", ".join(sorted(plan.reopened, key=sort_key))
        )
    ordered_open = ordered_open_leaves(plan)
    print(
        f"roadmap synchronized: {sum(plan.items.values())} complete, "
        f"{len(plan.items) - sum(plan.items.values())} open; "
        f"next {ordered_open[0] if ordered_open else 'none'}; "
        f"fingerprint {fingerprint}; {ledger_entries} ledger entries; "
        f"{reference_files} reference files verified"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
