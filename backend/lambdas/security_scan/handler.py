"""Lambda handler for static security scanning."""

from __future__ import annotations

import json
from typing import Any, Dict

from shared.utils.engine_bridge import ensure_analysis_engine_on_path
from shared.utils.logger import Logger

ensure_analysis_engine_on_path()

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
    """Scan code or config payload for security vulnerabilities."""
    try:
        raw_body = event.get("body", event)
        body = json.loads(raw_body) if isinstance(raw_body, str) else (raw_body or {})
        code = str(body.get("code") or body.get("content") or "")
        language = str(body.get("language") or body.get("type") or "python").lower()
        target = body.get("target", "code")

        logger.info(f"Starting security scan for target: {target}")

        parser_cls = _PARSERS.get(language, PythonParser)
        parsed = parser_cls().parse(code)
        vulnerabilities = SecurityAnalyzer().analyze(parsed)
        score = SecurityScorer().calculate_score(vulnerabilities)

        return {
            "statusCode": 200,
            "body": json.dumps({"vulnerabilities": vulnerabilities, "score": score}),
        }
    except Exception as exc:
        logger.error(f"Error scanning security: {exc}")
        return {"statusCode": 500, "body": json.dumps({"error": str(exc)})}
