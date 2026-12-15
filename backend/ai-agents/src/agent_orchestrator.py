"""Multi-agent architecture review orchestrator (Analyzer -> Adversary -> Critic)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from bedrock_wrapper import BedrockWrapper


_PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


class AgentOrchestrator:
    """Coordinate multi-agent architectural review using prompt templates and Bedrock/offline analysis."""

    def __init__(self, wrapper: BedrockWrapper | None = None):
        self.wrapper = wrapper or BedrockWrapper()

    def _load_prompt(self, filename: str) -> str:
        path = _PROMPTS_DIR / filename
        if path.is_file():
            return path.read_text(encoding="utf-8").strip()
        return ""

    def run_multi_agent_review(self, architecture_data: Dict[str, Any]) -> Dict[str, Any]:
        """Orchestrate Analyzer -> Adversary -> Critic review on an architecture payload."""
        analyzer_output = self._run_analyzer(architecture_data)
        adversary_output = self._run_adversary(architecture_data)
        critic_output = self._run_critic(analyzer_output, adversary_output)

        return {
            "final_verdict": critic_output,
            "details": {
                "analyzer": analyzer_output,
                "adversary": adversary_output,
            },
        }

    def _run_analyzer(self, architecture_data: Dict[str, Any]) -> Dict[str, Any]:
        components = architecture_data.get("components", [])
        connections = architecture_data.get("connections", [])
        patterns: List[str] = []
        bottlenecks: List[str] = []

        if len(components) >= 3:
            patterns.append("Layered / Distributed Service Architecture")
        elif components:
            patterns.append("Monolithic / Single-Tier Service")
        if any(c.get("type") == "database" for c in components) and len(
            [c for c in components if c.get("type") == "database"]
        ) == 1:
            bottlenecks.append("Single database instance may become a connection bottleneck at high concurrency.")

        prompt = f"{self._load_prompt('analyzer_agent.txt')}\n\nArchitecture:\n{json.dumps(architecture_data)}"
        summary = self.wrapper.invoke_model(
            prompt,
            fallback=f"Analyzed {len(components)} components and {len(connections)} connections.",
        )
        return {
            "patterns": patterns,
            "bottlenecks": bottlenecks,
            "summary": summary,
        }

    def _run_adversary(self, architecture_data: Dict[str, Any]) -> Dict[str, Any]:
        components = architecture_data.get("components", [])
        connections = architecture_data.get("connections", [])
        weaknesses: List[str] = []

        has_gateway = any("gateway" in str(c.get("name", "")).lower() or "gateway" in str(c.get("technology", "")).lower() for c in components)
        if not has_gateway and components:
            weaknesses.append("No API Gateway or rate-limiting perimeter detected (DDoS / abuse risk).")
        if not any(conn.get("encrypted") for conn in connections) and connections:
            weaknesses.append("Connections do not explicitly declare TLS/mTLS encryption in transit.")
        if len([c for c in components if c.get("type") == "database"]) == 1:
            weaknesses.append("Single point of failure: primary database lacks declared read replica or failover.")

        prompt = f"{self._load_prompt('adversary_agent.txt')}\n\nArchitecture:\n{json.dumps(architecture_data)}"
        summary = self.wrapper.invoke_model(
            prompt,
            fallback=" ; ".join(weaknesses) if weaknesses else "No critical structural weaknesses found.",
        )
        return {
            "weaknesses": weaknesses,
            "summary": summary,
        }

    def _run_critic(self, analyzer_output: Dict[str, Any], adversary_output: Dict[str, Any]) -> str:
        weaknesses = adversary_output.get("weaknesses", [])
        bottlenecks = analyzer_output.get("bottlenecks", [])
        recommendations: List[str] = []
        if weaknesses:
            recommendations.extend(weaknesses)
        if bottlenecks:
            recommendations.extend(bottlenecks)

        prompt = (
            f"{self._load_prompt('critic_agent.txt')}\n\n"
            f"Analyzer: {json.dumps(analyzer_output)}\nAdversary: {json.dumps(adversary_output)}"
        )
        fallback = (
            "Approved with recommendations: " + " | ".join(recommendations)
            if recommendations
            else "Architecture passed Analyzer and Adversary checks with no major risks."
        )
        return self.wrapper.invoke_model(prompt, fallback=fallback)
