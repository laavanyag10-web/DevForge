"""Unit tests for DevForge backend analysis-engine, ai-agents, and lambda handlers."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis-engine" / "src"))
sys.path.insert(0, str(ROOT / "ai-agents" / "src"))
sys.path.insert(0, str(ROOT / "lambdas"))

from analyzers.architecture_analyzer import ArchitectureAnalyzer
from analyzers.cost_analyzer import CostAnalyzer
from analyzers.security_analyzer import SecurityAnalyzer
from agent_orchestrator import AgentOrchestrator
from parsers.javascript_parser import JavaScriptParser
from parsers.python_parser import PythonParser
from parsers.rust_parser import RustParser
from parsers.solidity_parser import SolidityParser
from risk_scoring.security_scorer import SecurityScorer

from analyze_code.handler import lambda_handler as analyze_handler
from calculate_risk.handler import lambda_handler as risk_handler
from check_drift.handler import lambda_handler as drift_handler
from estimate_cost.handler import lambda_handler as cost_handler
from generate_blueprint.handler import lambda_handler as blueprint_handler
from generate_quiz import lambda_handler as quiz_handler
from mentor_console.handler import lambda_handler as mentor_handler
from security_scan.handler import lambda_handler as security_handler


def test_python_parser_extracts_ast_and_patterns():
    code = (
        "import boto3\n"
        "from fastapi import FastAPI\n"
        "API_KEY = 'secret_value_123456'\n"
        "def run_job(items):\n"
        "    for x in items:\n"
        "        for y in items:\n"
        "            if x == y:\n"
        "                return x\n"
    )
    parsed = PythonParser().parse(code)
    assert "boto3" in parsed["imports"]
    assert "fastapi" in parsed["imports"]
    assert parsed["functions"][0]["name"] == "run_job"
    assert parsed["functions"][0]["complexity"] >= 4
    assert "fastapi_app" in parsed["patterns"]
    assert "aws_sdk_usage" in parsed["patterns"]
    assert "nested_loops" in parsed["patterns"]
    assert "hardcoded_credentials" in parsed["patterns"]


def test_js_rust_solidity_parsers():
    js = JavaScriptParser().parse("import express from 'express';\nconst app = () => {};")
    assert "express" in js["imports"]
    assert "express_routing" in js["patterns"]

    rs = RustParser().parse("use tokio::runtime;\npub async fn serve() {}")
    assert "tokio" in rs["imports"]
    assert "async_runtime" in rs["patterns"]

    sol = SolidityParser().parse("contract Vault { function withdraw() public { msg.sender.call{value: 1}(\"\"); } }")
    assert sol["contracts"][0]["name"] == "Vault"
    assert "reentrancy_risk" in sol["patterns"]


def test_analyzers_and_scorer():
    clean = PythonParser().parse("def add(a, b):\n    return a + b\n")
    assert SecurityAnalyzer().analyze(clean) == []

    vuln_code = 'PASSWORD = "supersecret123"\nquery = "SELECT * FROM users WHERE id=" + uid\n'
    parsed_vuln = PythonParser().parse(vuln_code)
    issues = SecurityAnalyzer().analyze(parsed_vuln)
    assert len(issues) >= 2
    assert SecurityScorer().calculate_score(issues) < 100

    arch_findings = ArchitectureAnalyzer().analyze(
        JavaScriptParser().parse("import React from 'react';\nimport mongoose from 'mongoose';")
    )
    assert any(f["name"] == "Layer Bypass" for f in arch_findings)


def test_cost_analyzer_and_orchestrator():
    est = CostAnalyzer().estimate_architecture_cost(["AWS Lambda", "Amazon RDS"])
    assert est["total_monthly_cost"] > 0
    assert len(est["breakdown"]) == 2

    review = AgentOrchestrator().run_multi_agent_review(
        {
            "components": [{"id": "db", "type": "database", "name": "MainDB", "technology": "RDS"}],
            "connections": [{"source": "api", "target": "db", "type": "data_access"}],
        }
    )
    assert "final_verdict" in review
    assert review["details"]["adversary"]["weaknesses"]


def test_lambda_handlers_end_to_end():
    res_analyze = analyze_handler(
        {"body": json.dumps({"code": 'SECRET="abcdef123456"', "language": "python"})},
        None,
    )
    assert res_analyze["statusCode"] == 200
    assert json.loads(res_analyze["body"])["analysis"]["security_issues"]

    res_risk = risk_handler(
        {
            "body": json.dumps(
                {
                    "architecture": {
                        "components": [{"id": "a", "type": "service", "name": "API"}],
                        "connections": [{"source": "a", "target": "a", "type": "sync"}],
                    }
                }
            )
        },
        None,
    )
    assert res_risk["statusCode"] == 200
    assert json.loads(res_risk["body"])["cycles"] == [["a"]]

    res_drift = drift_handler(
        {
            "body": json.dumps(
                {
                    "code": "import pymongo\n",
                    "language": "python",
                    "blueprint": {"components": [{"name": "RDS", "technology": "Postgres"}]},
                }
            )
        },
        None,
    )
    assert res_drift["statusCode"] == 200
    assert json.loads(res_drift["body"])["drift_detected"] is True

    res_cost = cost_handler({"body": json.dumps({"components": ["lambda", "rds"]})}, None)
    assert res_cost["statusCode"] == 200
    assert json.loads(res_cost["body"])["total_monthly_cost"] > 0

    res_bp = blueprint_handler({"body": json.dumps({"requirements": "SaaS API", "architectureType": "serverless"})}, None)
    assert res_bp["statusCode"] == 200
    assert len(json.loads(res_bp["body"])["blueprint"]["components"]) == 3

    res_mentor = mentor_handler({"body": json.dumps({"message": "How do I scale?"})}, None)
    assert res_mentor["statusCode"] == 200

    res_sec = security_handler({"body": json.dumps({"code": "eval(user_input)", "language": "python"})}, None)
    assert res_sec["statusCode"] == 200
    assert json.loads(res_sec["body"])["score"] < 100

    res_quiz = quiz_handler({"body": json.dumps({"code": "for x in a:\n  for y in b:\n    pass", "language": "python"})}, None)
    assert res_quiz["statusCode"] == 200
    assert "question" in json.loads(res_quiz["body"])
