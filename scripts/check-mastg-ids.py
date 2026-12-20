#!/usr/bin/env python3
"""Fail if a MASTG test ID in skills/, semgrep-rules/ or README.md does not exist,
is deprecated, or (in skills/) is not a static test, at a given MASTG commit.

Usage: check-mastg-ids.py <path-to-mastg-checkout> <commit> [<path-to-maswe-checkout> <commit>]
With the MASWE pin, also fail if a skill cites a MASTG test whose `maswe:` ID is not in the
MASWE catalog at that pin, or is missing from that skill's "MASWE Weakness Coverage" table.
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


def main() -> int:
    if len(sys.argv) not in (3, 5):
        print(__doc__, file=sys.stderr)
        return 2
    mastg, pin = sys.argv[1:3]
    maswe, maswe_pin = sys.argv[3:5] if len(sys.argv) == 5 else (None, None)
    catalog = set(re.findall(r"MASWE-\d{4}", git(maswe, "ls-tree", "-r", "--name-only", maswe_pin))) if maswe else None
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
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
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
                    table = set(re.findall(r"MASWE-\d{4}", f.read_text(encoding="utf-8")))
                    for w in weaknesses[test_id]:
                        if w not in catalog:
                            problems.append(f"{where}: cites {w}, not in MASWE catalog at {maswe_pin}")
                        elif w not in table and f.parent.name != "masvs-checklist":
                            problems.append(f"{where}: cites {w}, missing from this skill's MASWE table")
    if problems:
        print(f"{len(problems)} MASTG ID problem(s) at {pin}:", file=sys.stderr)
        print("\n".join(f"  {p}" for p in problems), file=sys.stderr)
        return 1
    print(f"All MASTG IDs exist, are active and static at {pin}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
