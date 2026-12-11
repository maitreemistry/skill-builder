# Skill Specification

## Folder layout

```
<skill-name>/
├── SKILL.md          # required
├── scripts/          # optional: executable helpers
├── references/       # optional: docs loaded on demand
└── assets/           # optional: templates, boilerplate, static files
```

## Install locations

| Scope | Path | Visible in |
|---|---|---|
| Personal (default) | `~/.claude/skills/<name>/` | every project |
| Project | `<repo>/.claude/skills/<name>/` | that repo only (shareable via git) |

## SKILL.md frontmatter

YAML between `---` lines at the very top of the file.

| Field | Required | Rules |
|---|---|---|
| `name` | yes | lowercase letters, digits, hyphens; ≤ 64 chars; no leading/trailing/double hyphens; **must match folder name**; must not contain "claude" or "anthropic" |
| `description` | yes | non-empty, ≤ 1024 chars, no `<` or `>`; third person; what + when + triggers |
| `allowed-tools` | no | restrict tools the skill may use, e.g. `Read, Grep, Bash(git:*)` |
| `argument-hint` | no | hint shown after `/name`, e.g. `<file-path>` |

Quote the description in YAML if it contains `: ` or starts with a special character (`'`, `"`, `[`, `{`, `&`, `*`, `!`, `|`, `>`, `%`, `@`).

## Progressive disclosure

1. **Always loaded:** name + description (for every skill, every session). Keep them tight.
2. **Loaded on trigger:** the SKILL.md body. Aim for under ~300 lines.
3. **Loaded on demand:** files in `references/`, read only when SKILL.md says to. Unlimited size, but structure it.
4. **Never loaded, only run:** `scripts/`. Their source doesn't cost context, so put deterministic logic here.

## Linking

Use relative markdown links from SKILL.md: `[patterns](references/patterns.md)`. Tell Claude *when* to read each one ("Read X before writing Y").

For scripts, tell Claude to run them using the skill's folder path, e.g.
`python "<skill folder>/scripts/tool.py" <args>`.

## Writing style

- Imperative, addressed to Claude: "Run…", "Check…", "If X, do Y."
- Specific over general: name files, commands, formats.
- Explain *why* behind non-obvious rules.
- No personal data, secrets, or absolute machine paths.
