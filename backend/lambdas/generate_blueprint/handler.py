"""Lambda handler for architecture blueprint generation."""

from __future__ import annotations

import json
from typing import Any, Dict, List

from shared.clients.bedrock_client import BedrockClient
from shared.utils.logger import Logger

logger = Logger(__name__)
bedrock = BedrockClient()


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """Generate an architecture blueprint tailored to constraints/requirements."""
    try:
        raw_body = event.get("body", event)
        body = json.loads(raw_body) if isinstance(raw_body, str) else (raw_body or {})
        requirements = str(body.get("requirements") or body.get("domain") or "web application")
        arch_type = str(body.get("architectureType", "microservices")).lower()
        budget = float(body.get("budget", 200))

        logger.info(f"Generating blueprint for: {requirements[:50]}")

        components: List[Dict[str, Any]] = [
            {"id": "c1", "type": "gateway", "name": "API Gateway", "technology": "AWS API Gateway"}
        ]
        connections: List[Dict[str, Any]] = []

        if arch_type == "serverless" or budget < 100:
            components.extend(
                [
                    {"id": "c2", "type": "compute", "name": "Serverless Handlers", "technology": "AWS Lambda"},
                    {"id": "c3", "type": "database", "name": "Primary Store", "technology": "DynamoDB"},
                ]
            )
        elif arch_type == "monolith":
            components.extend(
                [
                    {"id": "c2", "type": "compute", "name": "Core Service", "technology": "ECS Fargate"},
                    {"id": "c3", "type": "database", "name": "Relational DB", "technology": "Amazon RDS"},
                ]
            )
        else:
            components.extend(
                [
                    {"id": "c2", "type": "compute", "name": "Auth Service", "technology": "ECS Fargate"},
                    {"id": "c3", "type": "compute", "name": "Worker Queue", "technology": "AWS SQS + Lambda"},
                    {"id": "c4", "type": "database", "name": "Primary DB", "technology": "Amazon RDS"},
                ]
            )
            connections.append({"source": "c1", "target": "c3", "type": "async"})
            connections.append({"source": "c3", "target": "c4", "type": "data_access"})

        connections.extend(
            [
                {"source": "c1", "target": "c2", "type": "sync"},
                {"source": "c2", "target": "c4" if len(components) > 3 else "c3", "type": "data_access"},
            ]
        )

        blueprint = {
            "id": "arch-devforge",
            "name": f"{arch_type.title()} Blueprint",
            "components": components,
            "connections": connections,
        }

        prompt = f"Generate an architecture blueprint for: {requirements} ({arch_type}, budget ${budget}/mo)"
        ai_response = bedrock.invoke(
            prompt,
            fallback=f"Generated {arch_type} blueprint with {len(components)} components within ${budget:.0f}/mo target.",
        )

        return {
            "statusCode": 200,
            "body": json.dumps({"blueprint": blueprint, "ai_commentary": ai_response}),
        }
    except Exception as exc:
        logger.error(f"Error generating blueprint: {exc}")
        return {"statusCode": 500, "body": json.dumps({"error": str(exc)})}
