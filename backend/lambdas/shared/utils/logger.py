"""Lightweight structured logger for DevForge Lambda handlers."""

from __future__ import annotations

import logging


class Logger:
    """Thin wrapper over stdlib logging matching Lambda handler usage."""

    def __init__(self, name: str):
        logging.basicConfig(level=logging.INFO)
        self._logger = logging.getLogger(name)

    def info(self, msg: str) -> None:
        self._logger.info(msg)

    def warning(self, msg: str) -> None:
        self._logger.warning(msg)

    def error(self, msg: str) -> None:
        self._logger.error(msg)
