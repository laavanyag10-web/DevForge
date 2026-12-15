"""Static security vulnerability analyzer for DevForge."""

from __future__ import annotations

import re
from typing import Any, Dict, List


_LINE_RULES = [
    (
        "SEC-001",
        "CRITICAL",
        "Hardcoded AWS access key detected",
        re.compile(r"AKIA[0-9A-Z]{16}"),
    ),
    (
        "SEC-002",
        "CRITICAL",
        "Hardcoded password or secret assignment detected",
        re.compile(r"""(?i)(password|passwd|pwd|secret|api[_-]?key|token)\s*[:=]\s*['"][^'"]{6,}['"]"""),
    ),
    (
        "SEC-003",
        "HIGH",
        "Potential SQL injection via dynamic string interpolation/concatenation",
        re.compile(r"""(?i)(SELECT|INSERT|UPDATE|DELETE)\b[^;\n]*(\+|\$\{|\.format\(|%s)"""),
    ),
    (
        "SEC-004",
        "HIGH",
        "Dynamic code execution (eval/exec) detected",
        re.compile(r"""\b(eval|exec)\s*\("""),
    ),
    (
        "SEC-005",
        "HIGH",
        "Subprocess invoked with shell=True",
        re.compile(r"""shell\s*=\s*True"""),
    ),
    (
        "SEC-006",
        "MEDIUM",
        "Insecure HTTP endpoint (non-TLS) or wildcard bind",
        re.compile(r"""http://(?!localhost|127\.0\.0\.1)"""),
    ),
]


class SecurityAnalyzer:
    """Analyze source code and parsed AST metadata for security vulnerabilities."""

    def analyze(self, parsed_code: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Return real security findings discovered in code or parsed patterns."""
        issues: List[Dict[str, Any]] = []
        seen: set[tuple[str, int | None]] = set()
        code = parsed_code.get("code", "")

        if code:
            for idx, line in enumerate(code.splitlines(), start=1):
                for rule_id, severity, description, regex in _LINE_RULES:
                    if regex.search(line):
                        key = (rule_id, idx)
                        if key not in seen:
                            seen.add(key)
                            issues.append(
                                {
                                    "id": rule_id,
                                    "severity": severity,
                                    "line": idx,
                                    "description": description,
                                }
                            )

        patterns = set(parsed_code.get("patterns", []))
        if "hardcoded_credentials" in patterns and not any(i["id"] in ("SEC-001", "SEC-002") for i in issues):
            issues.append(
                {
                    "id": "SEC-002",
                    "severity": "CRITICAL",
                    "description": "Hardcoded credentials detected",
                }
            )
        if "reentrancy_risk" in patterns:
            issues.append(
                {
                    "id": "SEC-007",
                    "severity": "HIGH",
                    "description": "Low-level external call in Solidity contract — verify checks-effects-interactions.",
                }
            )
        if "tx_origin_auth" in patterns:
            issues.append(
                {
                    "id": "SEC-008",
                    "severity": "HIGH",
                    "description": "Use of tx.origin for authorization is vulnerable to phishing attacks.",
                }
            )
        if "unsafe_code" in patterns:
            issues.append(
                {
                    "id": "SEC-009",
                    "severity": "MEDIUM",
                    "description": "Rust unsafe block detected — audit memory safety invariants.",
                }
            )

        return issues
