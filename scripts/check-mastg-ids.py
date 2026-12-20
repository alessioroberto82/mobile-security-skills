#!/usr/bin/env python3
"""Fail if a MASTG test ID in skills/, semgrep-rules/ or README.md does not exist,
is deprecated, or (in skills/) is not a static test, at a given MASTG commit.

Usage: check-mastg-ids.py <path-to-mastg-checkout> <commit> [<path-to-maswe-checkout> <commit>]
With the MASWE pin, also fail if a MASTG test cited by a skill has a `maswe:` ID that is not in
the MASWE catalog at that pin, or is missing from that skill's "MASWE Weakness Coverage" section
(masvs-checklist: from the MASWE cell of the same control row, ranges expanded). A `maswe:` ID that
the catalog maps to a different control than the checklist row is printed as a note, not a failure:
the MASTG test and the MASWE catalog disagree there, which this repo cannot fix.
A line is allowed to keep a deprecated/non-static ID if it says "deprecated" or
"dynamic" on the same line (a visible note for the reader).
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ID = re.compile(r"MASTG-TEST-\d{4}")


def git(mastg: str, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", mastg, *args], capture_output=True, text=True, check=True
    ).stdout


def load_catalog(maswe: str, pin: str) -> dict[str, list[str]]:
    """MASWE ID -> MASVS controls it maps to."""
    cat = {}
    for p in git(maswe, "ls-tree", "-r", "--name-only", pin).splitlines():
        m = re.fullmatch(r"weaknesses/MASVS-[A-Z]+/(MASWE-\d{4})\.md", p)
        if m:
            head = git(maswe, "show", f"{pin}:{p}").split("---")[1]
            v2 = re.search(r"masvs-v2:(.*?)(?=^\s{0,2}[\w-]+:|\Z)", head, re.M | re.S)
            cat[m.group(1)] = re.findall(r"MASVS-[A-Z]+-\d", v2.group(1)) if v2 else []
    return cat


def maswe_ids(text: str) -> set[str]:
    ids = set(re.findall(r"MASWE-\d{4}", text))
    for a, b in re.findall(r"MASWE-(\d{4}) through MASWE-(\d{4})", text):
        ids |= {f"MASWE-{n:04d}" for n in range(int(a), int(b) + 1)}
    return ids


def covered(text: str, line: str) -> tuple[set[str], str | None]:
    """MASWE IDs a skill declares for the line, and the MASVS control of a checklist row."""
    row = re.match(r"\| (MASVS-[A-Z]+-\d) \|", line)
    if row:
        return maswe_ids(line.split(" | ")[5]), row.group(1)
    section = text.split("### MASWE Weakness Coverage", 1)[-1]
    return maswe_ids(section), None


def main() -> int:
    if len(sys.argv) not in (3, 5):
        print(__doc__, file=sys.stderr)
        return 2
    mastg, pin = sys.argv[1:3]
    maswe, maswe_pin = sys.argv[3:5] if len(sys.argv) == 5 else (None, None)
    catalog = load_catalog(maswe, maswe_pin) if maswe else None
    notes: list[str] = []
    paths = {
        ID.search(p).group(0): p
        for p in git(mastg, "ls-tree", "-r", "--name-only", pin).splitlines()
        if re.search(r"MASTG-TEST-\d{4}\.md$", p)
    }
    cache: dict[str, tuple[str, list[str]]] = {}
    weaknesses: dict[str, list[str]] = {}

    def info(test_id: str) -> tuple[str, list[str]]:
        if test_id not in cache:
            head = git(mastg, "show", f"{pin}:{paths[test_id]}").split("---")[1]
            weaknesses[test_id] = re.findall(r"MASWE-\d{4}", "".join(re.findall(r"^maswe:.*$", head, re.M)))
            status = re.search(r"^status:\s*(\S+)", head, re.M)
            kind = re.search(r"^type:\s*(?:\[(.*?)\]|\n((?:- .*\n?)+))", head, re.M)
            types = re.findall(r"[a-z]+", (kind.group(1) or kind.group(2)) if kind else "")
            cache[test_id] = (status.group(1) if status else "", types)
        return cache[test_id]

    files = [*ROOT.glob("skills/*/SKILL.md"), *ROOT.glob("semgrep-rules/**/*.yaml"), ROOT / "README.md"]
    problems = []
    for f in files:
        in_skills = "skills" in f.relative_to(ROOT).parts[:1]
        text = f.read_text(encoding="utf-8")
        for n, line in enumerate(text.splitlines(), 1):
            noted = bool(re.search(r"deprecated|dynamic", line, re.I))
            for test_id in dict.fromkeys(ID.findall(line)):
                where = f"{f.relative_to(ROOT)}:{n} {test_id}"
                if test_id not in paths:
                    problems.append(f"{where}: does not exist at {pin}")
                    continue
                status, types = info(test_id)
                if status == "deprecated" and not noted:
                    problems.append(f"{where}: deprecated")
                elif in_skills and "static" not in types and not noted:
                    problems.append(f"{where}: not a static test ({','.join(types) or 'no type'})")
                if catalog and in_skills and test_id in weaknesses:
                    declared, control = covered(text, line)
                    if f.parent.name == "masvs-checklist" and control is None:
                        continue  # only the control rows declare MASWE for a checklist
                    for w in weaknesses[test_id]:
                        if w not in catalog:
                            problems.append(f"{where}: cites {w}, not in MASWE catalog at {maswe_pin}")
                        elif w in declared:
                            continue
                        elif control and control not in catalog[w]:
                            notes.append(f"{where}: cites {w}, the catalog maps it to {', '.join(catalog[w])}, not {control}")
                        else:
                            problems.append(f"{where}: cites {w}, missing from {'the ' + control + ' row' if control else 'the skill MASWE coverage section'}")
    if notes:
        print(f"{len(notes)} MASTG/MASWE disagreement note(s), not failures:", file=sys.stderr)
        print("\n".join(f"  {p}" for p in sorted(set(notes))), file=sys.stderr)
    if problems:
        print(f"{len(problems)} MASTG ID problem(s) at {pin}:", file=sys.stderr)
        print("\n".join(f"  {p}" for p in problems), file=sys.stderr)
        return 1
    print(f"All MASTG IDs exist, are active and static at {pin}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
