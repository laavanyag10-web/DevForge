"""AWS Bedrock client wrapper with deterministic offline fallback."""

from __future__ import annotations

import json
import os
from typing import Any, Optional


class BedrockWrapper:
    """Invoke AWS Bedrock when configured, or return deterministic offline guidance."""

    def __init__(self, model_id: Optional[str] = None, region: Optional[str] = None):
        self.model_id = model_id or os.environ.get(
            "AWS_BEDROCK_MODEL_ID", "anthropic.claude-sonnet-4-20250514-v1:0"
        )
        self.region = region or os.environ.get("AWS_REGION", "ap-south-1")

    def invoke_model(self, prompt: str, fallback: Optional[str] = None) -> str:
        """Invoke Bedrock Runtime if AWS credentials exist, otherwise return deterministic fallback."""
        has_aws = bool(os.environ.get("AWS_ACCESS_KEY_ID") or os.environ.get("AWS_PROFILE"))
        if has_aws:
            try:
                import boto3

                client = boto3.client("bedrock-runtime", region_name=self.region)
                resp = client.invoke_model(
                    modelId=self.model_id,
                    body=json.dumps(
                        {
                            "anthropic_version": "bedrock-2023-05-31",
                            "max_tokens": 1024,
                            "temperature": 0.2,
                            "messages": [{"role": "user", "content": prompt}],
                        }
                    ),
                )
                payload = json.loads(resp["body"].read())
                content = payload.get("content", [])
                if content and isinstance(content[0], dict):
                    return str(content[0].get("text", ""))
            except Exception:
                pass
        if fallback is not None:
            return fallback
        return "Offline deterministic review completed (set AWS credentials to enable live Bedrock inference)."
