---
name: skill-builder
description: Builds a complete, ready-to-use Claude Code skill from a short prompt. Use when the user asks to create, make, build, generate or scaffold a new skill (e.g. "/skill-builder a skill that writes commit messages", "make me a skill for reviewing SQL", "build a skill that converts CSV to JSON"). Produces SKILL.md plus any needed scripts/references/assets, validates it, and installs it to ~/.claude/skills so every project can use it. Not for editing or benchmarking existing skills.
---

# Skill Builder

Turn a short request into a finished, validated skill in one pass.

All paths below are relative to this skill's folder unless absolute. The skill's folder is the directory containing this SKILL.md.

## Step 1: Work out the request

From the user's prompt, determine:

| Field | Meaning |
|---|---|
| name | kebab-case, 2–4 words, verb-or-noun phrase (`commit-writer`, `sql-review`) |
| purpose | one sentence: what the skill accomplishes |
| triggers | 3–6 concrete phrases a user would type that should invoke it |
| inputs → outputs | what it receives (files, text, args) and what it produces |
| tools / language | CLIs, libraries, file formats involved |
| shape | Simple / Scripted / Reference / Template (see Step 2) |

**Ask only when unclear.** If something that would change the result is missing or ambiguous (target language, output format, which tool, scope), ask **all** questions at once, max 3, using AskUserQuestion. Otherwise choose sensible defaults and list them in the final report. Never ask about things you can decide yourself (name, wording, file layout).

Before writing, check `~/.claude/skills/<name>/`. If it exists, ask whether to overwrite or pick a new name.

## Step 2: Pick the shape

Read [references/patterns.md](references/patterns.md) for details and mini examples.

- **Simple:** only `SKILL.md`. For workflows, checklists, writing styles, review procedures.
- **Scripted:** adds `scripts/`. For deterministic work that has to run the same way each time (parsing, converting, validating, calling APIs). Prefer Python standard library; state any dependencies in SKILL.md.
- **Reference:** adds `references/`. For large domain knowledge (API specs, schemas, style guides) that Claude loads only when needed.
- **Template:** adds `assets/`. For boilerplate files the skill copies or fills in.

These can be combined. Add a folder only when it earns its place.

## Step 3: Write SKILL.md

Start from [assets/SKILL.template.md](assets/SKILL.template.md). Follow [references/skill-spec.md](references/skill-spec.md) for the rules.

**Frontmatter** (most important part: it decides whether the skill is ever used):
- `name`: must equal the folder name.
- `description`: follow [references/description-guide.md](references/description-guide.md). Say what it does + when to use it + concrete trigger phrases + what it is *not* for, in third person, under 1024 characters.

**Body**: write it as direct instructions to Claude (imperative: "Read the file…", not "This skill reads…"):
1. One-line purpose.
2. Numbered workflow steps, each specific and actionable.
3. One short example (input → output).
4. Edge cases and how to handle them.
5. "Don't" list: common mistakes to avoid.

Keep it under ~300 lines. Move long material into `references/` and link to it with a note on *when* to read it. Explain the reason behind non-obvious rules; Claude follows rules better when it knows why.

## Step 4: Write supporting files

- Scripts: runnable, take arguments (no hard-coded paths), print clear errors, exit non-zero on failure. Include usage in a docstring/header comment. **Run each script once** on a tiny sample to prove it works, then delete the sample.
- References: focused, scannable, with headings. Files over 100 lines get a table of contents at the top.
- Assets: real, usable content. No filler text.

## Step 5: Validate

Run the validator:

```
python "<this skill's folder>/scripts/validate_skill.py" "<new skill folder>"
```

It checks frontmatter, name/folder match, description quality, broken relative links, and leftover placeholders. Fix every error and re-run until it passes. Treat warnings as things to fix unless there's a reason not to.

Then do a quick trigger check in your head: write one prompt that **should** trigger the skill and one similar prompt that **should not**. Make sure the description tells them apart; tighten it if not.

## Step 6: Install and report

Default location: `~/.claude/skills/<name>/` (on Windows: `C:\Users\<user>\.claude\skills\<name>\`), which is available in all projects. If the user named a different location (such as a project's `.claude/skills/`), use that instead.

Report briefly:
- file tree of the new skill
- the final `description`
- defaults you assumed (if any)
- how to use it: `/<name> …` or just describe the task naturally
- note: a newly installed skill may need a new Claude Code session to appear

## Don't

- Don't write vague descriptions ("Helps with X"). They never trigger.
- Don't leave TODOs, placeholders, or example names in the output.
- Don't add `scripts/`, `references/` or `assets/` folders that sit empty.
- Don't put secrets, personal data, or machine-specific absolute paths in the generated skill.
- Don't ask more than one round of questions.
- Don't silently overwrite an existing skill.
