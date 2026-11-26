"""Fail-closed orchestration; external execution is injected through ports."""
from dataclasses import dataclass
from enum import Enum
from typing import Protocol


class Risk(str, Enum):
    LOW = "low"
    STANDARD = "standard"
    CRITICAL = "critical"


@dataclass(frozen=True)
class Task:
    id: str
    specification: str
    risk: Risk

    def __post_init__(self) -> None:
        if not self.id.strip() or not self.specification.strip():
            raise ValueError("Task ID and specification are required")


@dataclass(frozen=True)
class Evidence:
    revision: str
    tests: bool
    quality: bool
    security: bool
    review: bool

    def passes(self, revision: str) -> bool:
        return bool(revision) and self.revision == revision and all(
            (self.tests, self.quality, self.security, self.review)
        )


class Coder(Protocol):
    def implement(self, task: Task, feedback: Evidence | None) -> str: ...


class Verifier(Protocol):
    def verify(self, task: Task, revision: str) -> Evidence: ...


@dataclass(frozen=True)
class Result:
    status: str
    attempts: int
    revision: str | None = None


def run(task: Task, coder: Coder, verifier: Verifier, *, approved: bool = False,
        max_attempts: int = 3) -> Result:
    if not 1 <= max_attempts <= 5:
        raise ValueError("Attempt budget must be between 1 and 5")
    if task.risk is Risk.CRITICAL and not approved:
        return Result("approval_required", 0)
    feedback = None
    for attempt in range(1, max_attempts + 1):
        revision = coder.implement(task, feedback)
        if not revision.strip():
            return Result("blocked", attempt)
        feedback = verifier.verify(task, revision)
        if feedback.passes(revision):
            return Result("verified", attempt, revision)
    return Result("blocked", max_attempts, revision)
