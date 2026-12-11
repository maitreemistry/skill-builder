# Writing Descriptions That Trigger

Claude decides whether to use a skill from its `description` alone. A weak description means the skill is never used, or is used at the wrong time.

## Formula

```
<What it does, concretely>. Use when <situations / user intents>
(e.g. "<trigger phrase 1>", "<trigger phrase 2>", "<trigger phrase 3>").
<Key inputs/outputs or file types>. Not for <nearby things it should NOT handle>.
```

## Checklist

- [ ] Starts with a concrete verb: "Generates…", "Reviews…", "Converts…"
- [ ] Contains "Use when" (or equivalent) and real phrases users would type
- [ ] Mentions file types, tools, or domains by name (`.csv`, `git`, `PostgreSQL`)
- [ ] Says what it is **not** for if a neighbouring task could be confused with it
- [ ] Third person, no "I" / "you"
- [ ] 150–600 characters is the sweet spot; hard max 1024
- [ ] No `<` or `>` characters

## Good vs bad

**Bad:** `Helps with git.`
Too vague, with no triggers.

**Good:** `Writes Conventional Commits messages from staged git changes. Use when the user asks to write, draft or suggest a commit message, or says "commit this". Reads git diff --staged and outputs type(scope): summary plus body. Not for PR descriptions or changelogs.`

---

**Bad:** `A skill for SQL stuff that I made to review queries.`
First person, vague.

**Good:** `Reviews SQL queries for correctness, performance and injection risk. Use when the user asks to review, optimize, or check a SQL query or .sql file (PostgreSQL, MySQL, SQLite). Reports issues by severity with fixed versions. Not for designing schemas or writing migrations.`

---

**Bad:** `Converts files.`

**Good:** `Converts CSV files to JSON or JSON Lines with type inference. Use when the user asks to convert, transform or export .csv data to JSON, or needs CSV parsed into objects. Handles headers, quoting and custom delimiters via a bundled script.`

## Trigger test

Write two prompts:
1. **Should trigger:** a natural request for the skill's job.
2. **Should not trigger:** a nearby request that belongs elsewhere.

If the description can't tell them apart, add the distinguishing keyword or a "Not for…" clause.
