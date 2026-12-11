# Architecture

`skill-builder` is a Claude Code skill that turns a short prompt (e.g. "a skill that writes commit messages") into a complete, validated skill folder installed at `~/.claude/skills/<name>/`. It has no runtime services: it is a set of Markdown instructions that Claude follows, plus reference docs it reads on demand, a template, and one Python validator script (standard library only).

## System overview

```mermaid
flowchart LR
    user(("User"))
    cc{{"Claude Code<br/>/skill-builder prompt"}}

    subgraph skill["skill-builder"]
        skillmd["SKILL.md<br/>6-step workflow"]
        subgraph refs["references"]
            spec["skill-spec.md"]
            desc["description-guide.md"]
            patterns["patterns.md"]
        end
        template["assets/SKILL.template.md"]
        validator["scripts/validate_skill.py"]
    end

    output[("~/.claude/skills/new-skill<br/>SKILL.md + optional folders")]

    user -->|"short prompt"| cc
    cc -->|"loads"| skillmd
    skillmd -->|"read on demand"| refs
    skillmd -->|"starts from"| template
    cc -->|"writes files"| output
    validator -->|"checks"| output
    cc -->|"runs"| validator
    cc -->|"report"| user

    classDef store fill:#eef6ff,stroke:#4a7bd0
    class output store
```

- The user invokes `/skill-builder <prompt>` (or asks naturally). Claude Code loads `SKILL.md` because its description matches.
- `SKILL.md` is the orchestrator: it tells Claude which reference to read at each step, so the references cost context only when they're needed.
- `assets/SKILL.template.md` is the skeleton every generated `SKILL.md` starts from.
- `scripts/validate_skill.py` is the only executable part. Claude runs it against the generated folder and fixes errors until it passes.
- Output goes to the personal skills folder, so every project can use the new skill.

## Build workflow

```mermaid
flowchart TD
    start(["User prompt"]) --> analyse["1. Work out the request<br/>name, purpose, triggers, I/O, shape"]
    analyse --> unclear{"Key detail<br/>ambiguous?"}
    unclear -->|"yes"| ask["Ask up to 3 questions<br/>in one round"]
    unclear -->|"no"| exists
    ask --> exists{"Skill folder<br/>already exists?"}
    exists -->|"yes"| confirm["Ask: overwrite or rename"]
    exists -->|"no"| shape
    confirm --> shape["2. Pick shape<br/>Simple / Scripted / Reference / Template"]
    shape --> write["3. Write SKILL.md<br/>frontmatter + body"]
    write --> support["4. Write scripts, references, assets<br/>run scripts once on a sample"]
    support --> validate["5. Run validate_skill.py"]
    validate --> pass{"PASS?"}
    pass -->|"no"| fix["Fix errors"] --> validate
    pass -->|"yes"| trigger["Trigger check<br/>should vs should-not prompt"]
    trigger --> install(["6. Install and report"])
```

- Questions happen only once, and only when an answer would change the result. Everything else gets a default, and the defaults are listed in the final report.
- Overwriting an existing skill always needs confirmation.
- The validate → fix loop repeats until the validator exits 0.
- Shape selection (step 2) uses the decision table in `references/patterns.md`.

## Validator checks

```mermaid
flowchart LR
    input["skill folder path"] --> fm["Parse frontmatter"]
    fm --> name["name: kebab-case,<br/>max 64, matches folder"]
    fm --> descr["description: present, max 1024,<br/>no angle brackets, has Use when"]
    input --> ph["Scan text files<br/>for placeholders"]
    input --> links["Check relative links<br/>in SKILL.md"]
    input --> empty["Flag empty optional folders"]
    input --> size["Body size<br/>warn 300, error 500 lines"]
    name & descr & ph & links & empty & size --> result{"Errors?"}
    result -->|"yes"| fail["FAIL, exit 1"]
    result -->|"no"| ok["PASS, exit 0<br/>warnings allowed"]
```

- Errors block the result. Warnings (short or vague description, first-person wording, long body) are advisory.
- Code spans and fenced blocks in Markdown are stripped before the placeholder scan, so examples don't trigger false positives. Files in `assets/` are skipped because templates legitimately contain fill-in markers.

## Components

| Component | Responsibility | Key paths |
|---|---|---|
| Workflow | Orchestrates the 6-step build; trigger description | `SKILL.md` |
| Skill spec | Frontmatter rules, folder layout, install locations, progressive disclosure | `references/skill-spec.md` |
| Description guide | Formula, checklist and good/bad examples for trigger descriptions | `references/description-guide.md` |
| Shape patterns | Simple / Scripted / Reference / Template shapes and a selection table | `references/patterns.md` |
| Template | Skeleton for generated SKILL.md files | `assets/SKILL.template.md` |
| Validator | Static checks on a generated skill; exit code signals pass/fail | `scripts/validate_skill.py` |

## Notes

- This folder is a working copy. The live copy Claude Code loads is `~/.claude/skills/skill-builder/`, and changes made here must be copied there.
- The scan found no import edges, as expected: the files are linked by Markdown references in `SKILL.md`, not code imports. So the "module dependency" view is shown as the reference arrows in the system overview, not as a separate diagram.
- There's no deployment diagram because the repo has no deployment or infrastructure files.
- The diagrams were checked by hand against the Mermaid pitfalls checklist. `mmdc` isn't installed, so they weren't rendered.
