---
name: code-review
description: >-
  Performs a structured, severity-ranked review of code changes covering
  correctness bugs, security vulnerabilities, performance, and maintainability.
  Use when the user asks to review code, review a diff or pull request, audit a
  change for bugs or security issues, or sanity-check code before merging.
license: MIT
---

# Code Review

A disciplined reviewer that turns a raw diff into an actionable, severity-ranked
report. It separates real correctness/security bugs from style nits, cites exact
locations, and proposes concrete fixes.

## When to use this skill

Trigger on requests like:
- "Review this code / this diff / this PR."
- "Is there a bug in this change?"
- "Audit this for security issues before I merge."
- "Sanity-check my changes."

## Review workflow

Follow these steps in order. Do not skip step 1 — reviewing without the full
change set produces shallow, low-value findings.

### 1. Gather the change set

Determine what changed and read enough surrounding code to understand intent:
- If in a git repo, get the diff: `git diff`, `git diff --staged`, or
  `git diff main...HEAD` for a branch/PR.
- For a GitHub PR, use `gh pr diff <number>` and `gh pr view <number>`.
- Read the *full* function or class around each changed line, not just the diff
  hunk — most real bugs live in the interaction between changed and unchanged code.

### 2. Run the static triage pass (optional but recommended)

For a fast first pass over risky patterns, run the bundled analyzer:

```
python scripts/analyze_diff.py <path-or-diff-file>
```

It flags hardcoded secrets, dangerous calls (`eval`, `exec`, `pickle`), broad
`except:` clauses, oversized functions, and leftover `TODO`/`FIXME`/debug prints.
Treat its output as *leads to verify*, not final findings — confirm each by
reading the code. See `scripts/README.md` for usage.

### 3. Review against the rubric

Evaluate the change across these dimensions, in priority order. Detailed
checklists live in `references/` — load them as needed:

1. **Correctness** — logic errors, off-by-one, null/undefined handling, wrong
   conditionals, race conditions, unhandled error paths. (`references/review-rubric.md`)
2. **Security** — injection, auth/authz gaps, secrets, unsafe deserialization,
   SSRF, path traversal. (`references/security-checklist.md`)
3. **Performance** — N+1 queries, unbounded loops/memory, blocking I/O on hot
   paths, needless re-computation. (`references/performance-checklist.md`)
4. **Maintainability** — naming, duplication, dead code, missing tests for new
   logic, unclear ownership of invariants.

### 4. Write the report

Produce findings using this structure. Order by severity (Critical → Low). Omit
empty sections rather than padding them.

```
## Code Review Summary
<1–2 sentences: overall assessment and merge recommendation>

## Findings

### [SEVERITY] <short title>
- **Location:** path/to/file.py:42
- **Issue:** <what is wrong and why it matters>
- **Fix:** <concrete, minimal suggested change>
```

Severity definitions:
- **Critical** — will cause data loss, security breach, or production outage.
- **High** — incorrect behavior in common cases; must fix before merge.
- **Medium** — edge-case bug, missing test, or notable tech debt.
- **Low** — style, naming, minor cleanup. Group these; never let them dominate.

## Principles

- **Verify, don't speculate.** Every Critical/High finding must be backed by a
  specific line and a concrete failure scenario. If unsure, label it a question.
- **Signal over volume.** A review with 3 real bugs beats one with 30 nitpicks.
- **Be concrete.** Always show the fix, not just the complaint.
- **Respect intent.** Review the change against what it is trying to do, not how
  you would have written it from scratch.
