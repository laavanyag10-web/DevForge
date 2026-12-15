"""JavaScript/TypeScript structural parser for DevForge."""

from __future__ import annotations

import re
from typing import Any, Dict, List


_IMPORT_FROM_RE = re.compile(r"""import\s+[^;]*?\s+from\s+['"]([^'"]+)['"]""")
_REQUIRE_RE = re.compile(r"""require\(\s*['"]([^'"]+)['"]\s*\)""")
_EXPORT_RE = re.compile(r"""export\s+(?:default\s+)?(?:async\s+)?(?:function|const|class|let|var)\s+([A-Za-z_$][\w$]*)""")
_FUNC_RE = re.compile(
    r"""(?:export\s+)?(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(|"""
    r"""(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?\([^)]*\)\s*=>"""
)
_CREDENTIAL_RE = re.compile(
    r"""(?i)(password|passwd|secret|api[_-]?key|token)\s*[:=]\s*['"][^'"]{6,}['"]"""
)
_SQL_CONCAT_RE = re.compile(r"""(?i)(SELECT|INSERT|UPDATE|DELETE)\b[^;\n]*(\+|\$\{)""")


class JavaScriptParser:
    """Parse JavaScript and TypeScript code into functions, imports, exports, and patterns."""

    def parse(self, code: str) -> Dict[str, Any]:
        """Parse JavaScript/TypeScript code and extract structure and patterns."""
        functions = self._extract_functions(code)
        imports = self._extract_imports(code)
        exports = self._extract_exports(code)
        patterns = self._detect_patterns(code, imports)

        return {
            "language": "javascript",
            "functions": functions,
            "imports": imports,
            "exports": exports,
            "patterns": patterns,
            "code": code,
        }

    def _extract_functions(self, code: str) -> List[Dict[str, Any]]:
        functions: List[Dict[str, Any]] = []
        lines = code.splitlines()
        for idx, line in enumerate(lines, start=1):
            match = _FUNC_RE.search(line)
            if match:
                name = match.group(1) or match.group(2)
                if name:
                    branch_tokens = len(re.findall(r"\b(if|else if|for|while|switch|case|\?\?|\&\&|\|\|)\b", line))
                    functions.append({"name": name, "line": idx, "lines": 1, "complexity": 1 + branch_tokens})
        return functions

    def _extract_imports(self, code: str) -> List[str]:
        found = set(_IMPORT_FROM_RE.findall(code)) | set(_REQUIRE_RE.findall(code))
        return sorted(found)

    def _extract_exports(self, code: str) -> List[str]:
        return sorted(set(_EXPORT_RE.findall(code)))

    def _detect_patterns(self, code: str, imports: List[str]) -> List[str]:
        patterns: set[str] = set()
        joined = " ".join(imports).lower()
        if "express" in joined or "fastify" in joined or "koa" in joined:
            patterns.add("express_routing")
        if "react" in joined:
            patterns.add("react_component")
        if any(db in joined for db in ("mongoose", "prisma", "pg", "mysql", "mongodb", "typeorm", "sequelize")):
            patterns.add("database_connection")
            patterns.add("database_access")
        if "jsonwebtoken" in joined or "jose" in joined or "passport" in joined:
            patterns.add("jwt_authentication")
        if "aws-sdk" in joined or "@aws-sdk" in joined:
            patterns.add("aws_sdk_usage")
        if len(re.findall(r"\b(for|while)\s*\(", code)) >= 2:
            patterns.add("nested_loops")
        if _CREDENTIAL_RE.search(code) or "AKIA" in code:
            patterns.add("hardcoded_credentials")
        if _SQL_CONCAT_RE.search(code):
            patterns.add("sql_injection")
        if re.search(r"\beval\s*\(", code):
            patterns.add("dynamic_exec")
        return sorted(patterns)
