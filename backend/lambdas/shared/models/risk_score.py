"""Pydantic models for DevForge Lambda risk scoring."""

from __future__ import annotations

from pydantic import BaseModel


class RiskScores(BaseModel):
    """Multi-dimensional architectural risk scores."""

    architecture_risk: int
    security_posture: int
    scalability_readiness: int
    overengineering_risk: str
    cost_efficiency: int
