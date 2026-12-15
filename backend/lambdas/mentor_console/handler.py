"""Lambda handler for AI architectural mentor console."""

from __future__ import annotations

import json
from typing import Any, Dict

from shared.clients.bedrock_client import BedrockClient
from shared.utils.logger import Logger

logger = Logger(__name__)
bedrock = BedrockClient()


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """Handle AI Mentor questions with Bedrock or deterministic architectural guidance."""
    try:
        raw_body = event.get("body", event)
        body = json.loads(raw_body) if isinstance(raw_body, str) else (raw_body or {})
        user_message = str(body.get("message", "")).strip()
        context_data = body.get("context", {})

        logger.info(f"Mentor chat: {user_message[:30]}")

        prompt = (
            "You are an expert software architect mentor.\n"
            f"Context: {json.dumps(context_data)}\n"
            f"User Question: {user_message}\n"
            "Provide a helpful, educational response."
        )
        fallback = (
            f"Architectural guidance for '{user_message or 'your system'}': "
            "Separate API ingress from data persistence, enforce input validation at layer boundaries, "
            "and avoid synchronous single points of failure."
        )
        ai_response = bedrock.invoke(prompt, fallback=fallback)

        return {
            "statusCode": 200,
            "body": json.dumps(
                {
                    "response": ai_response,
                    "suggested_actions": ["Review Architecture Patterns", "Inspect Dependency Graph"],
                }
            ),
        }
    except Exception as exc:
        logger.error(f"Error in mentor console: {exc}")
        return {"statusCode": 500, "body": json.dumps({"error": str(exc)})}
