"""Shared Bedrock client with offline deterministic fallback."""

from __future__ import annotations

import json
import os
from typing import Optional


class BedrockClient:
    """Wrapper around AWS Bedrock Runtime with safe offline fallback."""

    def __init__(self, model_id: Optional[str] = None, region: Optional[str] = None):
        self.model_id = model_id or os.environ.get(
            "BEDROCK_MODEL_ID", "anthropic.claude-sonnet-4-20250514-v1:0"
        )
        self.region = region or os.environ.get("AWS_REGION", "ap-south-1")

    def invoke(self, prompt: str, fallback: Optional[str] = None) -> str:
        """Invoke Bedrock if AWS credentials are configured; otherwise return fallback."""
        has_aws = bool(os.environ.get("AWS_ACCESS_KEY_ID") or os.environ.get("AWS_PROFILE"))
        if has_aws:
            try:
                import boto3

                client = boto3.client("bedrock-runtime", region_name=self.region)
                response = client.invoke_model(
                    modelId=self.model_id,
                    body=json.dumps(
                        {
                            "anthropic_version": "bedrock-2023-05-31",
                            "messages": [{"role": "user", "content": prompt}],
                            "max_tokens": 1000,
                            "temperature": 0.3,
                        }
                    ),
                )
                body = json.loads(response["body"].read())
                content = body.get("content", [])
                if content and isinstance(content[0], dict):
                    return str(content[0].get("text", ""))
            except Exception:
                pass
        return fallback or "Generated via DevForge offline architectural advisor."
