"""Python AST parser for DevForge static and architectural analysis."""

from __future__ import annotations

import ast
import re
from typing import Any, Dict, List


_CREDENTIAL_RE = re.compile(
    r"""(?i)(password|passwd|pwd|secret|api[_-]?key|token)\s*=\s*["'][^"']{6,}["']"""
)
_AWS_KEY_RE = re.compile(r"AKIA[0-9A-Z]{16}")
_SQL_CONCAT_RE = re.compile(
    r"""(?i)(SELECT|INSERT|UPDATE|DELETE)\b[^;\n]*(\+|\.format\(|%s|\{[^}]+\})"""
)


def _node_complexity(node: ast.AST) -> int:
    complexity = 1
    for child in ast.walk(node):
        if isinstance(
            child,
            (
                ast.If,
                ast.For,
                ast.AsyncFor,
                ast.While,
                ast.ExceptHandler,
                ast.With,
                ast.AsyncWith,
                ast.IfExp,
                ast.comprehension,
            ),
        ):
            complexity += 1
        elif isinstance(child, ast.BoolOp):
            complexity += max(1, len(child.values) - 1)
    return complexity


def _max_loop_depth(node: ast.AST, depth: int = 0) -> int:
    is_loop = isinstance(node, (ast.For, ast.AsyncFor, ast.While))
    next_depth = depth + 1 if is_loop else depth
    best = next_depth
    for child in ast.iter_child_nodes(node):
        best = max(best, _max_loop_depth(child, next_depth))
    return best


class PythonParser:
    """Parse Python source code via stdlib ``ast`` and extract structure and patterns."""

    def parse(self, code: str) -> Dict[str, Any]:
        """Parse Python code and extract functions, classes, imports, and patterns."""
        imports: set[str] = set()
        functions: List[Dict[str, Any]] = []
        classes: List[Dict[str, Any]] = []
        patterns: set[str] = set()
        syntax_error: str | None = None

        try:
            tree = ast.parse(code)
        except SyntaxError as exc:
            syntax_error = f"{exc.msg} (line {exc.lineno})"
            tree = None

        if tree is not None:
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.add(alias.name.split(".")[0])
                elif isinstance(node, ast.ImportFrom) and node.module:
                    imports.add(node.module.split(".")[0])
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    end_line = getattr(node, "end_lineno", node.lineno) or node.lineno
                    functions.append(
                        {
                            "name": node.name,
                            "line": node.lineno,
                            "lines": max(1, end_line - node.lineno + 1),
                            "complexity": _node_complexity(node),
                            "async": isinstance(node, ast.AsyncFunctionDef),
                        }
                    )
                elif isinstance(node, ast.ClassDef):
                    classes.append({"name": node.name, "line": node.lineno})
                elif isinstance(node, ast.Call):
                    func = node.func
                    call_name = ""
                    if isinstance(func, ast.Name):
                        call_name = func.id
                    elif isinstance(func, ast.Attribute):
                        call_name = func.attr
                    if call_name in ("eval", "exec"):
                        patterns.add("dynamic_exec")
                    if call_name in ("Popen", "run", "call", "system"):
                        for kw in node.keywords:
                            if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                                patterns.add("shell_injection_risk")

            if _max_loop_depth(tree) >= 2:
                patterns.add("nested_loops")

        lower_imports = {i.lower() for i in imports}
        if "flask" in lower_imports:
            patterns.add("flask_app")
        if "fastapi" in lower_imports:
            patterns.add("fastapi_app")
        if "django" in lower_imports:
            patterns.add("django_app")
        if "boto3" in lower_imports or "botocore" in lower_imports:
            patterns.add("aws_sdk_usage")
        if lower_imports & {"sqlalchemy", "pymongo", "sqlite3", "psycopg2", "asyncpg", "motor", "redis"}:
            patterns.add("database_access")

        if _CREDENTIAL_RE.search(code) or _AWS_KEY_RE.search(code):
            patterns.add("hardcoded_credentials")
        if _SQL_CONCAT_RE.search(code):
            patterns.add("sql_injection")

        result: Dict[str, Any] = {
            "language": "python",
            "functions": sorted(functions, key=lambda f: f["line"]),
            "classes": sorted(classes, key=lambda c: c["line"]),
            "imports": sorted(imports),
            "patterns": sorted(patterns),
            "code": code,
        }
        if syntax_error:
            result["syntax_error"] = syntax_error
        return result
