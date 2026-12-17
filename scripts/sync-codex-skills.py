#!/usr/bin/env python3
"""Generate Codex Agent Skills from the Claude Code skill sources."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "skills"
TARGET_DIR = ROOT / ".agents" / "skills"
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)


def parse_source(path: Path) -> tuple[str, str, str, bool]:
    content = path.read_text(encoding="utf-8")
    match = FRONTMATTER.match(content)
    if match is None:
        raise ValueError(f"{path}: missing YAML frontmatter")

    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if line.startswith((" ", "\t")) or ":" not in line:
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip()

    name = fields.get("name", "")
    description = fields.get("description", "")
    if not name or not description:
        raise ValueError(f"{path}: frontmatter requires name and description")
    if name != path.parent.name:
        raise ValueError(f"{path}: skill name must match its directory")

    body = content[match.end() :].lstrip("\n")
    body = body.replace(
        "Audit the codebase at: `$ARGUMENTS`",
        "Audit the codebase at the path specified in the user's request.",
    )
    body = body.replace(
        "Analyze the codebase at: `$ARGUMENTS`",
        "Analyze the codebase at the path specified in the user's request.",
    )
    body = body.replace(
        "The developer is asking about: `$ARGUMENTS`",
        "The developer is asking about the topic described in the user's request.",
    )
    if "$ARGUMENTS" in body:
        raise ValueError(f"{path}: unconverted Claude Code argument placeholder")

    return name, description, body.rstrip() + "\n", fields.get(
        "disable-model-invocation"
    ) == "true"


def render_skill(name: str, description: str, body: str) -> str:
    return f"---\nname: {name}\ndescription: {description}\n---\n\n{body}"


def render_openai_metadata(name: str, description: str) -> str:
    display_name = name.replace("-", " ").title()
    short_description = description
    if len(short_description) > 80:
        short_description = short_description[:77].rsplit(" ", 1)[0] + "..."
    return (
        "interface:\n"
        f"  display_name: {json.dumps(display_name)}\n"
        f"  short_description: {json.dumps(short_description)}\n"
        "policy:\n"
        "  allow_implicit_invocation: false\n"
    )


def expected_files() -> dict[Path, str]:
    result: dict[Path, str] = {}
    for source_path in sorted(SOURCE_DIR.glob("*/SKILL.md")):
        name, description, body, explicit_only = parse_source(source_path)
        if explicit_only:
            description += " Invoke only when the user explicitly requests this skill."
        skill_dir = TARGET_DIR / name
        result[skill_dir / "SKILL.md"] = render_skill(name, description, body)
        if explicit_only:
            result[skill_dir / "agents" / "openai.yaml"] = render_openai_metadata(
                name, description
            )
    if not result:
        raise ValueError(f"No source skills found in {SOURCE_DIR}")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="fail if generated Codex skills are out of date",
    )
    args = parser.parse_args()

    try:
        expected = expected_files()
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1

    if args.check:
        stale = [
            path.relative_to(ROOT)
            for path, content in expected.items()
            if not path.is_file() or path.read_text(encoding="utf-8") != content
        ]
        if stale:
            print("Codex skill files are missing or out of date:", file=sys.stderr)
            for path in stale:
                print(f"  {path}", file=sys.stderr)
            print("Run: python3 scripts/sync-codex-skills.py", file=sys.stderr)
            return 1
        print(f"Codex skills are up to date ({len(expected)} generated files).")
        return 0

    for path, content in expected.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    print(f"Generated {len(expected)} Codex skill files under {TARGET_DIR}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
