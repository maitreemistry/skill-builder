#!/usr/bin/env python3
"""Validate a Claude Code skill folder.

Usage:
    python validate_skill.py <skill-folder>

Checks frontmatter, name/folder match, description quality, broken relative
links, leftover placeholders and empty folders. Exit code 0 = pass (warnings
allowed), 1 = errors found, 2 = bad usage.
"""
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
PLACEHOLDER_RE = re.compile(r"\{\{[^}]+\}\}|\bTO" r"DO\b|\bFIX" r"ME\b|\bTBD\b|lorem" r" ipsum", re.I)
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
VAGUE_STARTS = ("helps with", "a skill", "this skill", "skill for", "i ", "you ")


def parse_frontmatter(text):
    """Minimal YAML frontmatter parser for flat key: value pairs."""
    if not text.startswith("---"):
        return None, text
    lines = text.splitlines()
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, text
    data, key = {}, None
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", raw)
        if m and not raw.startswith((" ", "\t")):
            key, val = m.group(1), m.group(2).strip()
            if len(val) >= 2 and val[0] == val[-1] and val[0] in "'\"":
                val = val[1:-1]
            data[key] = val
        elif key:  # continuation line (folded/multiline)
            data[key] = (data[key] + " " + raw.strip()).strip()
    body = "\n".join(lines[end + 1:])
    return data, body


def strip_code(text):
    """Remove fenced and inline code so examples aren't flagged."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def validate(folder: Path):
    errors, warnings = [], []
    skill_md = folder / "SKILL.md"
    if not skill_md.is_file():
        return [f"SKILL.md not found in {folder}"], warnings

    text = skill_md.read_text(encoding="utf-8")
    fm, body = parse_frontmatter(text)
    if fm is None:
        return ["SKILL.md must start with YAML frontmatter between '---' lines"], warnings

    # name
    name = fm.get("name", "")
    if not name:
        errors.append("frontmatter: 'name' is missing")
    else:
        if not NAME_RE.match(name):
            errors.append(f"name '{name}' must be lowercase letters/digits/single hyphens")
        if len(name) > 64:
            errors.append("name exceeds 64 characters")
        if "claude" in name or "anthropic" in name:
            errors.append("name must not contain 'claude' or 'anthropic'")
        if name != folder.name:
            errors.append(f"name '{name}' does not match folder name '{folder.name}'")

    # description
    desc = fm.get("description", "")
    if desc in ("|", ">", "|-", ">-"):
        desc = ""
    if not desc:
        errors.append("frontmatter: 'description' is missing or empty")
    else:
        if len(desc) > 1024:
            errors.append(f"description is {len(desc)} chars (max 1024)")
        if "<" in desc or ">" in desc:
            errors.append("description must not contain '<' or '>'")
        if len(desc) < 80:
            warnings.append(f"description is short ({len(desc)} chars); add triggers and context")
        low = desc.lower()
        if not re.search(r"\buse (it |this )?(when|for|whenever)\b|\btrigger", low):
            warnings.append("description lacks a 'Use when...' clause describing when to trigger")
        if low.startswith(VAGUE_STARTS):
            warnings.append("description opens vaguely; start with a concrete verb")
        unquoted = re.sub(r'"[^"]*"', "", low)
        if re.search(r"\b(i|my|me)\b", unquoted):
            warnings.append("description should be third person (avoid I/my/me)")

    # placeholders across all text files
    for f in folder.rglob("*"):
        if not f.is_file() or f.suffix.lower() not in {".md", ".py", ".txt", ".json", ".yaml", ".yml", ".sh", ".js", ".ts", ".toml"}:
            continue
        try:
            content = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        scan = strip_code(content) if f.suffix.lower() == ".md" else content
        if f.parent.name == "assets" and f.parent.parent == folder:
            continue  # templates may legitimately contain fill-in markers
        for m in PLACEHOLDER_RE.finditer(scan):
            line = scan.count("\n", 0, m.start()) + 1
            rel = f.relative_to(folder)
            if f.suffix.lower() == ".py":
                warnings.append(f"{rel}:{line}: possible placeholder '{m.group(0)}'")
            else:
                errors.append(f"{rel}:~{line}: leftover placeholder '{m.group(0)}'")

    # broken relative links in SKILL.md
    for target in LINK_RE.findall(strip_code(body)):
        if re.match(r"^[a-z]+:", target) or target.startswith("#"):
            continue
        path = target.split("#")[0]
        if path and not (folder / path).exists():
            errors.append(f"broken link in SKILL.md: {target}")

    # empty optional folders
    for sub in ("scripts", "references", "assets"):
        d = folder / sub
        if d.is_dir() and not any(d.iterdir()):
            errors.append(f"'{sub}/' exists but is empty; remove it")

    # body size
    body_lines = len(body.splitlines())
    if body_lines > 500:
        errors.append(f"SKILL.md body is {body_lines} lines; move detail into references/")
    elif body_lines > 300:
        warnings.append(f"SKILL.md body is {body_lines} lines; consider moving detail into references/")
    if not body.strip():
        errors.append("SKILL.md body is empty")

    return errors, warnings


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    if len(sys.argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        sys.exit(2)
    folder = Path(sys.argv[1]).expanduser().resolve()
    if not folder.is_dir():
        print(f"ERROR: not a directory: {folder}", file=sys.stderr)
        sys.exit(2)
    errors, warnings = validate(folder)
    for e in errors:
        print(f"ERROR   {e}")
    for w in warnings:
        print(f"WARNING {w}")
    if errors:
        print(f"\nFAIL: {len(errors)} error(s), {len(warnings)} warning(s)")
        sys.exit(1)
    print(f"PASS: {folder.name} ({len(warnings)} warning(s))")


if __name__ == "__main__":
    main()
