#!/usr/bin/env python3
"""Static triage pass for the code-review skill.

Scans source files or a unified-diff file for high-signal risky patterns and
prints a severity-ranked summary. Standard library only — no install needed.

Usage:
    python scripts/analyze_diff.py path/to/file.py
    python scripts/analyze_diff.py path/to/changes.diff
    python scripts/analyze_diff.py src/            # recurse a directory
    git diff | python scripts/analyze_diff.py -    # read a diff from stdin

Output is intended as *leads to verify* by reading the code, not as final
review findings.
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

# Each rule: (severity, label, compiled regex, why-it-matters note)
RULES = [
    ("CRITICAL", "Hardcoded secret",
     re.compile(r"""(?i)(password|passwd|secret|api[_-]?key|token|aws_access_key_id)\s*[:=]\s*['"][^'"]{6,}['"]"""),
     "Credentials committed to source can leak; move to env/secret manager."),
    ("CRITICAL", "Dangerous dynamic execution",
     re.compile(r"\b(eval|exec)\s*\(|\bos\.system\s*\(|subprocess\.\w+\([^)]*shell\s*=\s*True"),
     "Arbitrary code/command execution risk, especially with untrusted input."),
    ("HIGH", "Unsafe deserialization",
     re.compile(r"\b(pickle\.loads?|yaml\.load)\s*\(|marshal\.loads?\s*\("),
     "Deserializing untrusted data can execute arbitrary code; use safe loaders."),
    ("HIGH", "Possible SQL string-building",
     re.compile(r"""(?i)(select|insert|update|delete)\b.*?\+\s*\w+|execute\(\s*f['"]"""),
     "String-concatenated SQL invites injection; use parameterized queries."),
    ("MEDIUM", "Broad exception swallow",
     re.compile(r"except\s*:\s*$|except\s+Exception\s*:\s*(#.*)?$"),
     "Bare/over-broad except hides real errors; catch specific types."),
    ("MEDIUM", "Mutable default argument",
     re.compile(r"def\s+\w+\([^)]*=\s*(\[\]|\{\})"),
     "Mutable default args are shared across calls; use None sentinel."),
    ("LOW", "Leftover debug / TODO",
     re.compile(r"\b(TODO|FIXME|XXX)\b|\bprint\(|\bconsole\.log\(|breakpoint\(\)"),
     "Cleanup before merge; may be unintended debug output."),
]

SEVERITY_ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
TEXT_SUFFIXES = {".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rb", ".java",
                 ".php", ".sh", ".yml", ".yaml", ".sql", ".diff", ".patch", ".txt"}


@dataclass
class Finding:
    severity: str
    label: str
    location: str
    line_text: str
    note: str


def scan_text(name: str, text: str) -> list[Finding]:
    findings: list[Finding] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        # In a diff, only consider added lines and ignore the +++ header.
        if line.startswith("+++") or line.startswith("---"):
            continue
        probe = line[1:] if line.startswith("+") else line
        for severity, label, pattern, note in RULES:
            if pattern.search(probe):
                findings.append(Finding(severity, label, f"{name}:{lineno}",
                                        probe.strip()[:120], note))
    return findings


def iter_files(target: Path):
    if target.is_dir():
        for p in target.rglob("*"):
            if p.is_file() and p.suffix in TEXT_SUFFIXES \
                    and not any(part in SKIP_DIRS for part in p.parts):
                yield p
    else:
        yield target


def collect(arg: str) -> list[Finding]:
    if arg == "-":
        return scan_text("<stdin>", sys.stdin.read())
    target = Path(arg)
    if not target.exists():
        sys.exit(f"error: path not found: {arg}")
    findings: list[Finding] = []
    for path in iter_files(target):
        try:
            findings.extend(
                scan_text(str(path), path.read_text(encoding="utf-8", errors="replace")))
        except OSError as exc:  # noqa: PERF203 - clarity over micro-perf
            print(f"warning: could not read {path}: {exc}", file=sys.stderr)
    return findings


def report(findings: list[Finding]) -> int:
    if not findings:
        print("No risky patterns flagged. (Still review logic by hand.)")
        return 0
    findings.sort(key=lambda f: (SEVERITY_ORDER[f.severity], f.location))
    counts: dict[str, int] = {}
    for f in findings:
        counts[f.severity] = counts.get(f.severity, 0) + 1
    summary = ", ".join(f"{counts[s]} {s.lower()}"
                        for s in ("CRITICAL", "HIGH", "MEDIUM", "LOW") if s in counts)
    print(f"Static triage: {len(findings)} lead(s) to verify ({summary})\n")
    for f in findings:
        print(f"[{f.severity}] {f.label}")
        print(f"  - location: {f.location}")
        print(f"  - line:     {f.line_text}")
        print(f"  - why:      {f.note}\n")
    # Non-zero exit if anything Critical/High, so CI can gate on it.
    return 1 if counts.get("CRITICAL") or counts.get("HIGH") else 0


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] in {"-h", "--help"}:
        print(__doc__)
        return 0 if argv and argv[0] in {"-h", "--help"} else 2
    return report(collect(argv[0]))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
