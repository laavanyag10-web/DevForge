"""Bridge helper so Lambda handlers import analysis-engine modules cleanly."""

from __future__ import annotations

import sys
from pathlib import Path


def ensure_analysis_engine_on_path() -> None:
    engine_src = Path(__file__).resolve().parents[3] / "analysis-engine" / "src"
    if str(engine_src) not in sys.path:
        sys.path.insert(0, str(engine_src))
