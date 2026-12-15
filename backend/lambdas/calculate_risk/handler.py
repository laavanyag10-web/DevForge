"""Lambda handler for architecture risk score calculation."""

from __future__ import annotations

import json
from typing import Any, Dict

from shared.models.risk_score import RiskScores
from shared.utils.engine_bridge import ensure_analysis_engine_on_path
from shared.utils.logger import Logger

ensure_analysis_engine_on_path()

from graph.dependency_graph import DependencyGraph

logger = Logger(__name__)


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """Calculate architectural, security, scalability, and cost scores from an architecture graph."""
    try:
        raw_body = event.get("body", event)
        body = json.loads(raw_body) if isinstance(raw_body, str) else (raw_body or {})
        architecture_data = body.get("architecture") or body

        components = architecture_data.get("components", [])
        connections = architecture_data.get("connections", [])
        constraints = architecture_data.get("constraints", {})

        graph = DependencyGraph()
        for comp in components:
            cid = str(comp.get("id") or comp.get("name"))
            graph.add_component(cid, comp)
        for conn in connections:
            src = str(conn.get("source", ""))
            dst = str(conn.get("target", ""))
            if src and dst:
                graph.add_dependency(src, dst, str(conn.get("type", "sync")))

        cycles = graph.get_cycles()
        has_gateway = any("gateway" in str(c.get("name", "")).lower() or "gateway" in str(c.get("technology", "")).lower() for c in components)
        db_count = sum(1 for c in components if c.get("type") == "database")

        arch_risk = min(10, 2 + len(cycles) * 3 + (2 if len(components) > 8 and not connections else 0))
        sec_posture = max(1, min(10, 7 + (2 if has_gateway else -2) - len(cycles)))
        scalability = max(1, min(10, 6 + (2 if db_count >= 1 else -1) - len(cycles) * 2))

        team_size = int(constraints.get("teamSize", 4) or 4)
        if len(components) > team_size * 3:
            overeng = "high"
        elif len(components) > team_size * 1.5:
            overeng = "medium"
        else:
            overeng = "low"

        cost_eff = max(1, min(10, 9 - len(components) // 3))

        scores = RiskScores(
            architecture_risk=arch_risk,
            security_posture=sec_posture,
            scalability_readiness=scalability,
            overengineering_risk=overeng,
            cost_efficiency=cost_eff,
        )

        return {
            "statusCode": 200,
            "body": json.dumps({**scores.model_dump(), "cycles": cycles}),
        }
    except Exception as exc:
        logger.error(f"Error calculating risk: {exc}")
        return {"statusCode": 500, "body": json.dumps({"error": str(exc)})}
