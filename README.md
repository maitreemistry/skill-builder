# skill-builder

A [Claude Code](https://docs.claude.com/en/docs/claude-code) skill that builds other skills. You give it a one-line description; it produces a complete, validated skill folder and installs it so every project can use it.

```
/skill-builder a skill that writes conventional commit messages from staged changes
```

## What it does

1. **Works out the request:** name, purpose, trigger phrases, inputs and outputs. It asks at most one round of questions (3 max), and only when something important is unclear. Otherwise it picks sensible defaults and reports them.
2. **Picks a shape** for the new skill:
   - **Simple:** `SKILL.md` only (workflows, checklists, review procedures)
   - **Scripted:** adds `scripts/` (parsing, converting, validating)
   - **Reference:** adds `references/` (large domain docs loaded on demand)
   - **Template:** adds `assets/` (boilerplate files)
3. **Writes `SKILL.md`:** a description written to trigger at the right time, plus imperative instructions, an example, edge cases and a "don't" list.
4. **Writes any supporting files** and runs each script once on a sample.
5. **Validates** the result with the bundled checker, and fixes issues until it passes.
6. **Installs** the skill to `~/.claude/skills/<name>/` and reports the file tree, description and usage.

## Repository layout

```
skill-builder/
├── SKILL.md                       # the workflow Claude follows
├── references/
│   ├── skill-spec.md              # frontmatter rules, folder layout, install locations
│   ├── description-guide.md       # how to write descriptions that trigger, good/bad examples
│   └── patterns.md                # the four skill shapes, with mini examples
├── assets/
│   └── SKILL.template.md          # skeleton for generated SKILL.md files
├── scripts/
│   └── validate_skill.py          # static checker for any skill folder
└── docs/
    └── ARCHITECTURE.md            # diagrams of how the pieces fit together
```

## Installation

Clone into your personal skills folder so it's available in every project:

```bash
# macOS / Linux
git clone https://github.com/maitreemistry/skill-builder ~/.claude/skills/skill-builder

# Windows (PowerShell)
git clone https://github.com/maitreemistry/skill-builder "$env:USERPROFILE\.claude\skills\skill-builder"
```

Start a new Claude Code session, then run `/skill-builder <what the skill should do>`, or just ask for one: "make me a skill that reviews SQL queries".

**Requirement:** Python 3.8+ for the validator (standard library only).

## Validator

`scripts/validate_skill.py` can be used on its own to check any skill:

```bash
python scripts/validate_skill.py path/to/my-skill
```

It checks:

- frontmatter is present; `name` is kebab-case, at most 64 characters and matches the folder name
- `description` is present, at most 1024 characters, has no angle brackets, and includes a "Use when…" clause
- no leftover placeholders (`TODO`, `FIXME`, `{{…}}`) outside code examples
- relative links in `SKILL.md` point to files that exist
- no empty `scripts/`, `references/` or `assets/` folders
- the `SKILL.md` body stays a reasonable length

Exit code `0` means pass (warnings allowed) and `1` means errors were found.

## Example output

Running `/skill-builder a skill which creates architecture flowcharts of a repo` produced a `repo-architecture` skill with:

- a scanner script (languages, manifests, docker-compose services, import graph)
- a Mermaid style reference
- a workflow that writes `docs/ARCHITECTURE.md` with overview, dependency, request-flow and deployment diagrams

## Author

Maitree Mistry
