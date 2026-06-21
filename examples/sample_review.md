# Example Review Output

This is the kind of report the skill produces for `examples/sample_change.py`,
after running the triage pass and confirming each lead by reading the code.

---

## Code Review Summary

Do not merge. The change contains two critical security issues (a hardcoded
live-format API key and a SQL injection) plus a guaranteed runtime crash in
`average([])`. Fixes below are minimal and self-contained.

## Findings

### [CRITICAL] SQL injection in get_user
- **Location:** examples/sample_change.py:17
- **Issue:** `user_id` is concatenated directly into the query string, so a
  caller passing `"1 OR 1=1"` (or worse) controls the WHERE clause.
- **Fix:** Use a parameterized query:
  `cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))`.

### [CRITICAL] Hardcoded API key
- **Location:** examples/sample_change.py:10
- **Issue:** A live-format secret is committed to source; anyone with repo access
  gets the key, and it persists in git history.
- **Fix:** Read from the environment: `API_KEY = os.environ["API_KEY"]`, and
  rotate the exposed key.

### [HIGH] Unsafe YAML deserialization
- **Location:** examples/sample_change.py:39
- **Issue:** `yaml.load(raw)` with the default loader can instantiate arbitrary
  Python objects from untrusted input → remote code execution.
- **Fix:** `yaml.safe_load(raw)`.

### [HIGH] Division by zero in average
- **Location:** examples/sample_change.py:26
- **Issue:** `average([])` raises `ZeroDivisionError`; the empty case is the
  default argument, so this is easy to hit.
- **Fix:** Guard it: `if not numbers: return 0` (or raise a clear ValueError).

### [MEDIUM] Mutable default argument
- **Location:** examples/sample_change.py:21
- **Issue:** `numbers=[]` is shared across calls; future mutation would leak
  between invocations.
- **Fix:** `def average(numbers=None): numbers = numbers or []`.

### [MEDIUM] find_first is O(n²) and silently returns None
- **Location:** examples/sample_change.py:32
- **Issue:** `items.index(target)` rescans the list on every iteration, and the
  function returns `None` implicitly when `target` is absent, which callers may
  not expect.
- **Fix:** `return items.index(target) if target in items else -1`, or use
  `enumerate` and return explicitly.
