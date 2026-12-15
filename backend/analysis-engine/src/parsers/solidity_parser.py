"""Solidity structural parser for DevForge."""

from __future__ import annotations

import re
from typing import Any, Dict, List


_CONTRACT_RE = re.compile(r"\b(?:contract|library|interface)\s+([A-Za-z_]\w*)")
_IMPORT_RE = re.compile(r"""import\s+[^;]*['"]([^'"]+)['"]\s*;""")
_FN_RE = re.compile(r"\bfunction\s+([A-Za-z_]\w*)\s*\(")


class SolidityParser:
    """Parse Solidity smart contracts and extract contracts, imports, and patterns."""

    def parse(self, code: str) -> Dict[str, Any]:
        """Parse Solidity code and extract contracts, imports, and security patterns."""
        contracts = [{"name": name} for name in _CONTRACT_RE.findall(code)]
        imports = sorted(set(_IMPORT_RE.findall(code)))
        functions = [{"name": name} for name in _FN_RE.findall(code)]

        patterns: set[str] = set()
        if "Ownable" in code:
            patterns.add("ownable")
        if "Pausable" in code:
            patterns.add("pausable")
        if ".call{" in code or ".call.value(" in code:
            patterns.add("reentrancy_risk")
        if "tx.origin" in code:
            patterns.add("tx_origin_auth")

        return {
            "language": "solidity",
            "contracts": contracts,
            "functions": functions,
            "imports": imports,
            "patterns": sorted(patterns),
            "code": code,
        }
