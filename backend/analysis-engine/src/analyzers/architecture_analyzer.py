"""Architecture and drift analyzer for DevForge."""

from __future__ import annotations

from typing import Any, Dict, List, Optional


_DB_LIBRARIES = {
    "pymongo",
    "mongoose",
    "mongodb",
    "sqlalchemy",
    "psycopg2",
    "asyncpg",
    "sqlite3",
    "prisma",
    "pg",
    "mysql",
    "redis",
    "boto3",
}


class ArchitectureAnalyzer:
    """Analyze parsed code against architectural constraints and best practices."""

    def analyze(
        self,
        parsed_code: Dict[str, Any],
        blueprint: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """Identify architectural patterns, complexity bottlenecks, and blueprint drift."""
        findings: List[Dict[str, Any]] = []
        patterns = set(parsed_code.get("patterns", []))
        imports = [imp.lower() for imp in parsed_code.get("imports", [])]
        functions = parsed_code.get("functions", [])

        for pattern, label in (
            ("mvc", "MVC Architecture"),
            ("fastapi_app", "FastAPI Service Layer"),
            ("flask_app", "Flask Microservice"),
            ("express_routing", "Express HTTP Routing"),
            ("react_component", "React UI Component"),
        ):
            if pattern in patterns:
                findings.append({"type": "pattern", "name": label})

        if parsed_code.get("syntax_error"):
            findings.append(
                {
                    "type": "violation",
                    "name": "Syntax Error",
                    "severity": "high",
                    "description": parsed_code["syntax_error"],
                }
            )

        if "nested_loops" in patterns:
            findings.append(
                {
                    "type": "violation",
                    "name": "Scalability Bottleneck (Nested Loops)",
                    "severity": "medium",
                    "description": "Detected nested loop structures that may degrade to O(n^2) under load.",
                }
            )

        for fn in functions:
            complexity = fn.get("complexity", 1)
            if complexity >= 10:
                findings.append(
                    {
                        "type": "violation",
                        "name": "High Cyclomatic Complexity",
                        "severity": "medium",
                        "line": fn.get("line"),
                        "description": f"Function '{fn.get('name')}' has cyclomatic complexity {complexity} (>= 10).",
                    }
                )

        if "react_component" in patterns and "database_access" in patterns:
            findings.append(
                {
                    "type": "violation",
                    "name": "Layer Bypass",
                    "severity": "high",
                    "description": "UI component directly imports a database client instead of calling an API service.",
                }
            )

        if blueprint:
            allowed_techs = {
                str(comp.get("technology", "")).lower()
                for comp in blueprint.get("components", [])
            } | {
                str(comp.get("name", "")).lower()
                for comp in blueprint.get("components", [])
            }
            for imp in imports:
                base = imp.split("/")[0].lstrip("@")
                if base in _DB_LIBRARIES and allowed_techs:
                    if not any(base in tech for tech in allowed_techs):
                        findings.append(
                            {
                                "type": "drift",
                                "name": "Undeclared Data Dependency",
                                "severity": "high",
                                "description": f"Imported '{imp}' which is not declared in the approved architecture blueprint.",
                            }
                        )

        return findings
