# code-review — an Agent Skill for Claude

A portable **Agent Skill** that gives an AI agent a disciplined, repeatable code
review process: gather the full change set, run a static triage pass, evaluate
against severity-ranked checklists (correctness, security, performance,
maintainability), and emit an actionable report with exact locations and concrete
fixes.

> An *Agent Skill* is a self-contained folder — instructions plus optional
> scripts and reference material — that an AI coding agent (e.g. Claude Code)
> loads on demand to perform a specialized task well and consistently.

## Why this exists

Ad-hoc "review my code" prompts produce shallow, inconsistent results. This skill
encodes a real review methodology so the output is structured, severity-ranked,
and backed by specific lines and fixes — every time.

## Project structure

```
code-review/
├── SKILL.md                      # Entry point: metadata + the review workflow
├── README.md                     # This file
├── scripts/
│   ├── analyze_diff.py           # Zero-dependency static triage (stdlib only)
│   └── README.md                 # Script usage & exit codes
├── references/                   # Loaded on demand (progressive disclosure)
│   ├── review-rubric.md          # Correctness & maintainability
│   ├── security-checklist.md     # Injection, authz, secrets, crypto
│   └── performance-checklist.md  # N+1, complexity, memory, I/O
└── examples/
    ├── sample_change.py          # Deliberately flawed input
    └── sample_review.md          # The report the skill produces for it
```

## Design highlights

- **Progressive disclosure.** `SKILL.md` stays short and points to `references/`
  detail only when a given dimension is being reviewed — keeping the agent's
  context lean.
- **Tools as leverage.** `analyze_diff.py` does fast pattern triage so the agent
  spends its reasoning on confirming and explaining real issues, not grepping.
- **Severity-first output.** A fixed report schema (Critical → Low) makes results
  scannable and CI-gateable (the script exits non-zero on Critical/High).
- **Verify-don't-speculate principle.** Findings must cite a line and a concrete
  failure scenario, suppressing low-value nitpicks.

## Try it

```bash
# Static triage on the bundled flawed sample
python scripts/analyze_diff.py examples/sample_change.py

# Or against your own diff
git diff | python scripts/analyze_diff.py -
```

Then compare the agent's full review against `examples/sample_review.md`.

## Installing as a Claude Code skill

Place this folder where your agent discovers skills (for Claude Code, a
`code-review/` directory under `.claude/skills/` in a project, or under
`~/.claude/skills/` globally). The agent reads `SKILL.md`'s `description` to
decide when to invoke it.

## License

MIT
