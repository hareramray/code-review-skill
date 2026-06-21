# Correctness & Maintainability Rubric

Load this when reviewing for logic correctness and long-term health.

## Correctness checklist

- **Boundaries:** off-by-one in loops/slices; empty collection; single element;
  max/min values; integer overflow where relevant.
- **Null / undefined:** every value that can be `None`/`null`/`undefined` is
  guarded before use. Optional chaining doesn't silently swallow real bugs.
- **Conditionals:** `&&`/`||` and `and`/`or` precedence; negation mistakes;
  inverted comparisons; `==` vs `is` / `===`.
- **Error paths:** failures are handled, not just the happy path. Resources are
  released on error (files, locks, connections, transactions).
- **Concurrency:** shared mutable state guarded; no check-then-act races; async
  results actually awaited; no unhandled promise/future rejections.
- **State & side effects:** function does what its name claims; no surprising
  mutation of inputs; idempotency where callers assume it.
- **Return contracts:** all code paths return the documented type; no implicit
  `None`/`undefined` leaking to callers.

## Maintainability checklist

- **Tests:** new logic has tests covering the bug-prone branches above. Changed
  behavior updates existing tests rather than deleting assertions.
- **Naming:** names reveal intent; no `data2`, `tmp`, `flag` for load-bearing
  values.
- **Duplication:** copy-pasted logic is extracted only if it shares a *reason to
  change*, not just shape.
- **Dead code:** unused vars, unreachable branches, commented-out blocks removed.
- **Invariants:** assumptions that must hold are asserted or documented, not left
  implicit.

## Reviewer questions to ask the diff

1. What is the *one thing* this change is supposed to do? Does every hunk serve it?
2. What input would break this? Is that input possible?
3. If this fails in production at 3 a.m., is the failure visible and recoverable?
