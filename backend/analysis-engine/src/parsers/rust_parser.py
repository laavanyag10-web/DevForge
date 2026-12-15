"""Rust structural parser for DevForge."""

from __future__ import annotations

import re
from typing import Any, Dict, List


_USE_RE = re.compile(r"^\s*use\s+([A-Za-z_][\w:]*)", re.MULTILINE)
_FN_RE = re.compile(r"^\s*(?:pub\s+)?(?:async\s+)?fn\s+([A-Za-z_]\w*)\s*\(", re.MULTILINE)


class RustParser:
    """Parse Rust source code and extract functions, imports, and patterns."""

    def parse(self, code: str) -> Dict[str, Any]:
        """Parse Rust code and extract functions, crates, and patterns."""
        imports = sorted({m.split("::")[0] for m in _USE_RE.findall(code)})
        functions: List[Dict[str, Any]] = []
        for idx, line in enumerate(code.splitlines(), start=1):
            m = _FN_RE.match(line)
            if m:
                functions.append({"name": m.group(1), "line": idx, "complexity": 1})

        patterns: set[str] = set()
        if "tokio" in imports or "async fn " in code:
            patterns.add("async_runtime")
        if "serde" in imports:
            patterns.add("serialization")
        if "axum" in imports or "actix_web" in imports or "rocket" in imports:
            patterns.add("web_server")
        if re.search(r"\bunsafe\s*\{", code):
            patterns.add("unsafe_code")

        return {
            "language": "rust",
            "functions": functions,
            "imports": imports,
            "patterns": sorted(patterns),
            "code": code,
        }
