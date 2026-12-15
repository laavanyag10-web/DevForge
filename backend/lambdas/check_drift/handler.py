"""Lambda handler for architecture drift detection."""

from __future__ import annotations

import json
from typing import Any, Dict, List

from shared.utils.engine_bridge import ensure_analysis_engine_on_path
from shared.utils.logger import Logger

ensure_analysis_engine_on_path()

from analyzers.architecture_analyzer import ArchitectureAnalyzer
from parsers.javascript_parser import JavaScriptParser
from parsers.python_parser import PythonParser

logger = Logger(__name__)


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """Compare current implementation/state against expected blueprint state."""
    try:
        raw_body = event.get("body", event)
        body = json.loads(raw_body) if isinstance(raw_body, str) else (raw_body or {})

        items: List[Dict[str, Any]] = []
        code = body.get("code")
        blueprint = body.get("blueprint") or body.get("expected_state") or {}
        if isinstance(code, str) and code.strip():
            language = str(body.get("language", "python")).lower()
            parsed = JavaScriptParser().parse(code) if language in ("javascript", "typescript") else PythonParser().parse(code)
            for finding in ArchitectureAnalyzer().analyze(parsed, blueprint=blueprint if isinstance(blueprint, dict) else None):
                if finding.get("type") in ("drift", "violation"):
                    items.append(
                        {
                            "component": body.get("fileName", "code"),
                            "issue": finding.get("description", finding.get("name")),
                            "severity": finding.get("severity", "medium"),
                        }
                    )
        else:
            current = body.get("current_state") or {}
            expected = body.get("expected_state") or {}
            expected_names = {c.get("name") for c in expected.get("components", []) if isinstance(c, dict)}
            for comp in current.get("components", []):
                name = comp.get("name") if isinstance(comp, dict) else str(comp)
                if expected_names and name not in expected_names:
                    items.append(
                        {
                            "component": name,
                            "issue": f"Component '{name}' is not in the expected architecture blueprint",
                            "severity": "high",
                        }
                    )

        return {
            "statusCode": 200,
            "body": json.dumps({"drift_detected": len(items) > 0, "items": items}),
        }
    except Exception as exc:
        logger.error(f"Error checking drift: {exc}")
        return {"statusCode": 500, "body": json.dumps({"error": str(exc)})}
