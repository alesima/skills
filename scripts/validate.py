#!/usr/bin/env python3
"""Validate every SKILL.md: frontmatter present, name matches folder,
description non-empty. Exits 1 with one line per problem."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def frontmatter(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fields = {}
    current = None
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        if line.startswith((" ", "\t")) and current:
            fields[current] += " " + line.strip()
            continue
        if ":" in line:
            key, _, value = line.partition(":")
            current = key.strip()
            fields[current] = value.strip().strip("\"'")
    return None


def unquoted_colon(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return False
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line.startswith((" ", "\t")) or ":" not in line:
            continue
        key, _, value = line.partition(":")
        if key.strip() != "description":
            continue
        value = value.strip()
        if value.startswith((">", "|")):
            return False
        return ": " in value and not value.startswith(('"', "'"))
    return False


def main():
    errors = []
    skills = sorted(ROOT.glob("skills/*/*/SKILL.md"))
    if not skills:
        errors.append("no skills found under skills/<category>/<name>/SKILL.md")
    for path in skills:
        folder = path.parent.name
        fields = frontmatter(path)
        if fields is None:
            errors.append(f"{path.relative_to(ROOT)}: missing YAML frontmatter")
            continue
        if fields.get("name") != folder:
            errors.append(f"{path.relative_to(ROOT)}: name={fields.get('name')!r} != folder {folder!r}")
        if not fields.get("description"):
            errors.append(f"{path.relative_to(ROOT)}: empty description")
        if unquoted_colon(path):
            errors.append(f"{path.relative_to(ROOT)}: description contains ': ' unquoted — wrap the value in double quotes")
    if errors:
        print("\n".join(errors))
        return 1
    print(f"OK: {len(skills)} skills valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
