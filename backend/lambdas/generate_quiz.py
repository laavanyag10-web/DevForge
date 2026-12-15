"""Lambda handler for comprehension quiz generation with deterministic fallback."""

from __future__ import annotations

import json
import os
from typing import Any, Dict

import boto3

MODEL_ID = os.environ.get("BEDROCK_MODEL_ID", "anthropic.claude-sonnet-4-20250514-v1:0")
bedrock = None


def _offline_quiz(code: str, language: str) -> Dict[str, Any]:
    lower = code.lower()
    if "select " in lower and ("+" in code or "${" in code or ".format(" in code):
        return {
            "question": f"What is the primary security risk in this {language} database query?",
            "options": [
                "SQL injection from concatenating/interpolating untrusted input into the query",
                "Using too many database indexes",
                "Memory leak from static strings",
                "Excessive TLS handshake latency",
            ],
            "correct_index": 0,
            "explanation": "Building SQL statements via string concatenation allows attackers to alter query structure; use parameterized queries instead.",
            "difficulty": "medium",
        }
    if "for " in lower and lower.count("for ") >= 2:
        return {
            "question": "How can nested loop lookups over large collections typically be optimized?",
            "options": [
                "Index one collection in a hash map/set to reduce lookup time from O(n^2) to O(n)",
                "Convert all variables to global scope",
                "Replace loops with sleep delays",
                "Remove error handling blocks",
            ],
            "correct_index": 0,
            "explanation": "Pre-indexing with a hash map or set turns repeated linear scans into O(1) average lookups.",
            "difficulty": "easy",
        }
    return {
        "question": f"What is the best practice when integrating this {language} module into a layered architecture?",
        "options": [
            "Validate inputs at the boundary and keep external side effects behind explicit service interfaces",
            "Hardcode environment secrets directly inside source files",
            "Bypass service interfaces from UI components",
            "Disable logging and error checks in production",
        ],
        "correct_index": 0,
        "explanation": "Boundary validation and clear service separation prevent security bugs and architectural drift.",
        "difficulty": "easy",
    }


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    try:
        body = json.loads(event["body"]) if "body" in event else (event or {})
        code = body.get("code", "")
        language = body.get("language", "javascript")

        if not code:
            return error_response(400, "Code is required")

        if len(code) > 50000:
            return error_response(413, "Payload size exceeds 50000 characters maximum limits.")

        quiz = None
        has_aws = bool(os.environ.get("AWS_ACCESS_KEY_ID") or os.environ.get("AWS_PROFILE"))
        if has_aws:
            try:
                global bedrock
                if bedrock is None:
                    bedrock = boto3.client("bedrock-runtime")
                prompt = (
                    f"Generate a single multiple-choice comprehension question about this {language} code.\n\n"
                    f"CODE:\n{code[:500]}\n\n"
                    "Return ONLY valid JSON with keys: question, options, correct_index, explanation, difficulty."
                )
                response = bedrock.invoke_model(
                    modelId=MODEL_ID,
                    body=json.dumps(
                        {
                            "anthropic_version": "bedrock-2023-05-31",
                            "messages": [{"role": "user", "content": prompt}],
                            "max_tokens": 1000,
                            "temperature": 0.7,
                        }
                    ),
                )
                response_body = json.loads(response["body"].read())
                quiz_text = response_body["content"][0]["text"]
                quiz_text = quiz_text.replace("```json", "").replace("```", "").strip()
                quiz = json.loads(quiz_text)
            except Exception:
                quiz = None

        if quiz is None:
            quiz = _offline_quiz(code, language)

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
            },
            "body": json.dumps(quiz),
        }
    except Exception as exc:
        return error_response(500, str(exc))


def error_response(code: int, message: str) -> Dict[str, Any]:
    return {
        "statusCode": code,
        "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
        "body": json.dumps({"error": message}),
    }
