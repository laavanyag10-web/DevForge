"""Pydantic models for DevForge Lambda architecture blueprints."""

from __future__ import annotations

from typing import List
from pydantic import BaseModel, Field


class ArchitectureComponent(BaseModel):
    id: str
    type: str
    name: str
    technology: str


class ArchitectureConnection(BaseModel):
    source: str
    target: str
    type: str


class Architecture(BaseModel):
    id: str
    name: str
    components: List[ArchitectureComponent] = Field(default_factory=list)
    connections: List[ArchitectureConnection] = Field(default_factory=list)
