# Skill Shapes

Pick one, or combine them. Add a folder only when it earns its place.

## 1. Simple (SKILL.md only)

**Use for:** workflows, checklists, review procedures, writing styles, conventions.

```
commit-writer/
└── SKILL.md
```

Body sketch:
```markdown
# Commit Writer
1. Run `git diff --staged`. If empty, tell the user nothing is staged and stop.
2. Pick a type: feat, fix, docs, refactor, test, chore.
3. Write `type(scope): summary` (≤ 72 chars, imperative), blank line, body explaining why.
## Example
Input: staged rename of `utils.js` → `helpers.js`
Output: `refactor(utils): rename utils module to helpers`
```

## 2. Scripted (adds scripts/)

**Use for:** deterministic work where code is more reliable than prose: parsing, format conversion, validation, calculations, API calls.

```
csv-to-json/
├── SKILL.md
└── scripts/
    └── convert.py
```

Rules:
- Prefer the Python standard library. If you need third-party packages, say so in SKILL.md and handle `ImportError` with an install hint.
- Take inputs as CLI arguments; print results to stdout; errors to stderr; non-zero exit on failure.
- SKILL.md tells Claude exactly how to run it and how to read the output.

## 3. Reference (adds references/)

**Use for:** large domain knowledge such as API docs, schemas, company style guides, and lookup tables.

```
brand-voice/
├── SKILL.md
└── references/
    ├── tone.md
    └── banned-words.md
```

Rules:
- SKILL.md says *when* to read each file ("Before writing headlines, read references/tone.md").
- One topic per file. Add a table of contents to files over 100 lines.

## 4. Template (adds assets/)

**Use for:** boilerplate the skill copies or fills in, such as project scaffolds, document templates, and config files.

```
fastapi-scaffold/
├── SKILL.md
└── assets/
    ├── main.py
    └── pyproject.toml
```

Rules:
- Assets are real, working files. Mark fill-in spots clearly (e.g. `{{project_name}}`) and tell Claude in SKILL.md how to fill each one.

## Choosing quickly

| The request mentions… | Shape |
|---|---|
| "steps", "process", "checklist", "style", "review" | Simple |
| "convert", "parse", "validate", "calculate", "fetch" | Scripted |
| "according to our docs/spec/guide", big domain rules | Reference |
| "scaffold", "template", "boilerplate", "starter" | Template |
