#!/usr/bin/env python3
"""Render or check the MASWE catalog embedded in skills/maswe-mapper/SKILL.md.

Usage: render-maswe-catalog.py <path-to-maswe-checkout> <commit> [--write | --check]
  (no flag)  print the catalog table
  --write    replace the block between the catalog markers in the skill
  --check    fail if the embedded block differs from the catalog at <commit>, if a
             MASWE ID used in skills/ is not in the catalog, or if a MASWE ID in a
             masvs-checklist row is not mapped to that control by the catalog

MASWE renumbers (Aug 2026: 118 -> 78 IDs), so the pin is part of the block.
Fails if a weakness has no title or no MASVS controls (a changed file format).
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "maswe-mapper" / "SKILL.md"
BLOCK = re.compile(r"(<!-- catalog:start.*?-->\n).*?(<!-- catalog:end -->)", re.DOTALL)


def git(repo: str, *args: str) -> str:
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout


def load(repo: str, commit: str) -> dict[str, tuple[str, str, list[str]]]:
    """MASWE ID -> (group, title, MASVS controls)."""
    result = {}
    for path in sorted(git(repo, "ls-tree", "-r", "--name-only", commit).splitlines()):
        m = re.fullmatch(r"weaknesses/(MASVS-[A-Z]+)/(MASWE-\d{4})\.md", path)
        if not m:
            continue
        head = git(repo, "show", f"{commit}:{path}").split("---")[1]
        title = re.search(r"^title:\s*(.+)$", head, re.M)
        v2 = re.search(r"masvs-v2:(.*?)(?=^\s{0,2}[\w-]+:|\Z)", head, re.M | re.S)
        controls = re.findall(r"MASVS-[A-Z]+-\d", v2.group(1)) if v2 else []
        if not title or not controls:
            raise SystemExit(f"{path}: no title or no masvs-v2 controls; the file format changed")
        result[m.group(2)] = (m.group(1), title.group(1).strip().strip("\"'"), controls)
    if not result:
        raise SystemExit("no weaknesses found")
    return result


def render(cat: dict[str, tuple[str, str, list[str]]]) -> str:
    rows = [f"| {i} | {g} | {t} | {', '.join(c)} |" for i, (g, t, c) in cat.items()]
    return "| MASWE ID | Group | Weakness | MASVS controls |\n|---|---|---|---|\n" + "\n".join(rows) + "\n"


def usage_problems(cat: dict[str, tuple[str, str, list[str]]]) -> list[str]:
    problems = []
    for f in sorted((ROOT / "skills").glob("*/SKILL.md")):
        text = BLOCK.sub("", f.read_text(encoding="utf-8"))
        for i in sorted(set(re.findall(r"MASWE-\d{4}", text))):
            if i not in cat:
                problems.append(f"{f.relative_to(ROOT)}: {i} is not in the catalog")
    for line in (ROOT / "skills" / "masvs-checklist" / "SKILL.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| (MASVS-[A-Z]+-\d) \|", line)
        if not m:
            continue
        cell = line.split(" | ")[5]
        ids = set(re.findall(r"MASWE-\d{4}", cell))
        for a, b in re.findall(r"MASWE-(\d{4}) through MASWE-(\d{4})", cell):
            ids |= {f"MASWE-{n:04d}" for n in range(int(a), int(b) + 1)}
        for i in sorted(ids):
            if i in cat and m.group(1) not in cat[i][2]:
                problems.append(f"masvs-checklist: {i} is listed under {m.group(1)}, the catalog maps it to {', '.join(cat[i][2])}")
    return problems


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    repo, commit = sys.argv[1:3]
    mode = sys.argv[3] if len(sys.argv) > 3 else ""
    short = git(repo, "rev-parse", "--short", commit).strip()
    cat = load(repo, commit)
    body = render(cat)
    if not mode:
        print(body, end="")
        return 0
    text = SKILL.read_text(encoding="utf-8")
    new = BLOCK.sub(lambda m: f"<!-- catalog:start MASWE {short} -->\n{body}{m.group(2)}", text)
    if mode == "--write":
        SKILL.write_text(new, encoding="utf-8")
        print(f"Catalog written ({len(cat)} weaknesses, MASWE {short}).")
        return 0
    if mode == "--check":
        problems = ([f"embedded catalog differs from MASWE {short}; run --write"] if new != text else []) + usage_problems(cat)
        if problems:
            print("\n".join(problems), file=sys.stderr)
            return 1
        print(f"MASWE catalog ({len(cat)} weaknesses, {short}) matches, and every MASWE ID in skills/ is valid for its control.")
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
