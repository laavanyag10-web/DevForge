"""Lambda handler for AWS monthly architecture cost estimation."""

from __future__ import annotations

import json
from typing import Any, Dict

from shared.utils.engine_bridge import ensure_analysis_engine_on_path
from shared.utils.logger import Logger

ensure_analysis_engine_on_path()

from analyzers.cost_analyzer import CostAnalyzer

logger = Logger(__name__)


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """Estimate monthly AWS infrastructure costs for submitted components."""
    try:
        raw_body = event.get("body", event)
        body = json.loads(raw_body) if isinstance(raw_body, str) else (raw_body or {})
        components = body.get("components") or body.get("services") or []
        logger.info(f"Estimating cost for {len(components)} components")

        estimate = CostAnalyzer().estimate_architecture_cost(components)
        return {"statusCode": 200, "body": json.dumps(estimate)}
    except Exception as exc:
        logger.error(f"Error estimating cost: {exc}")
        return {"statusCode": 500, "body": json.dumps({"error": str(exc)})}
