# scripts/analyze_diff.py

A zero-dependency static triage pass used in **step 2** of the code-review
workflow. It scans source files or a unified diff for high-signal risky patterns
and prints a severity-ranked list of *leads to verify*.

## Usage

```bash
# A single file
python scripts/analyze_diff.py path/to/file.py

# A whole directory (recurses, skips .git/node_modules/etc.)
python scripts/analyze_diff.py src/

# A saved diff/patch file
python scripts/analyze_diff.py changes.diff

# A live git diff from stdin
git diff | python scripts/analyze_diff.py -
```

## What it flags

| Severity | Pattern |
|----------|---------|
| CRITICAL | Hardcoded secrets, `eval`/`exec`/`os.system`/`shell=True` |
| HIGH     | Unsafe deserialization (`pickle`, `yaml.load`), string-built SQL |
| MEDIUM   | Bare/broad `except`, mutable default arguments |
| LOW      | `TODO`/`FIXME`, stray `print`/`console.log`/`breakpoint()` |

## Exit codes

- `0` — nothing flagged, or only Medium/Low leads.
- `1` — at least one Critical/High lead (so it can gate a CI step).
- `2` — bad invocation.

## Important

The analyzer finds *patterns*, not *bugs*. Every hit must be confirmed by reading
the surrounding code. It is a starting point for the human/LLM review, never a
substitute for it.
