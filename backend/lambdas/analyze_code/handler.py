"""Lambda handler for multi-language code & architecture analysis."""

from __future__ import annotations

import json
from typing import Any, Dict

from shared.utils.engine_bridge import ensure_analysis_engine_on_path
from shared.utils.logger import Logger

ensure_analysis_engine_on_path()

from analyzers.architecture_analyzer import ArchitectureAnalyzer
from analyzers.security_analyzer import SecurityAnalyzer
from parsers.javascript_parser import JavaScriptParser
from parsers.python_parser import PythonParser
from parsers.rust_parser import RustParser
from parsers.solidity_parser import SolidityParser
from risk_scoring.security_scorer import SecurityScorer

logger = Logger(__name__)

_PARSERS = {
    "python": PythonParser,
    "javascript": JavaScriptParser,
    "typescript": JavaScriptParser,
    "rust": RustParser,
    "solidity": SolidityParser,
}


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """Analyze source code and return patterns, security issues, drift, and risk scores."""
    try:
        raw_body = event.get("body", event)
        body = json.loads(raw_body) if isinstance(raw_body, str) else (raw_body or {})
        code = body.get("code", "")
        language = str(body.get("language", "python")).lower()
        blueprint = body.get("blueprint")

        logger.info(f"Analyzing {language} code")

        parser_cls = _PARSERS.get(language, PythonParser)
        parsed = parser_cls().parse(code)
        security_issues = SecurityAnalyzer().analyze(parsed)
        arch_findings = ArchitectureAnalyzer().analyze(parsed, blueprint=blueprint)
        security_score = SecurityScorer().calculate_score(security_issues)

        functions = parsed.get("functions", [])
        avg_complexity = (
            round(sum(f.get("complexity", 1) for f in functions) / len(functions), 2)
            if functions
            else 1.0
        )

        violations = [f for f in arch_findings if f.get("type") in ("violation", "drift")]
        scalability_risk = min(10, 2 + (2 if "nested_loops" in parsed.get("patterns", []) else 0) + int(avg_complexity > 6) * 3)

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
            },
            "body": json.dumps(
                {
                    "analysis": {
                        "patterns_detected": parsed.get("patterns", []),
                        "imports": parsed.get("imports", []),
                        "complexity_score": avg_complexity,
                        "security_issues": security_issues,
                        "architecture_violations": violations,
                    },
                    "risk_scores": {
                        "security": round((100 - security_score) / 10, 1),
                        "scalability": scalability_risk,
                        "overengineering": min(10, len(parsed.get("imports", []))),
                        "cost": 3,
                    },
                    "request_id": getattr(context, "aws_request_id", "local-dev"),
                }
            ),
        }
    except Exception as exc:
        logger.error(f"Error analyzing code: {exc}")
        return {"statusCode": 500, "body": json.dumps({"error": str(exc)})}
