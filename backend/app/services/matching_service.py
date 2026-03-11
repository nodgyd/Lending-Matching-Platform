"""Orchestrates matching runs and enriches results with lender names."""

from __future__ import annotations

from typing import TypedDict
from uuid import UUID

from sqlalchemy.orm import Session

from app.infrastructure.models import Lender, MatchResult
from app.matching.engine import MatchingEngine
from app.repositories import ApplicationRepository


class _MatchResultItem(TypedDict):
    result: MatchResult
    lender_name: str | None


class MatchingService:
    """Runs the matching engine and returns results with lender names attached."""

    __slots__ = ("_db", "_engine")

    def __init__(self, db: Session) -> None:
        self._db = db
        self._engine = MatchingEngine()

    def run(self, application_id: UUID) -> list[_MatchResultItem]:
        """Run matching for an application. Returns list of { result, lender_name }."""
        results: list[MatchResult] = self._engine.run_matching(self._db, application_id)
        return [
            {"result": r, "lender_name": self._lender_name(r.lender_id)}
            for r in results
        ]

    def _lender_name(self, lender_id: UUID) -> str | None:
        lender = self._db.get(Lender, lender_id)
        return lender.name if lender else None
