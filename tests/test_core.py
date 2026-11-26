import pytest

from engineering.core import Evidence, Risk, Task, run


class Coder:
    def implement(self, task, feedback):
        return "abc"


class Verifier:
    def __init__(self, evidence):
        self.evidence = evidence

    def verify(self, task, revision):
        return self.evidence


@pytest.mark.parametrize("field", ["tests", "quality", "security", "review"])
def test_failed_gate_blocks(field):
    checks = dict(tests=True, quality=True, security=True, review=True)
    checks[field] = False
    result = run(Task("1", "fix", Risk.LOW), Coder(), Verifier(Evidence("abc", **checks)))
    assert result.status == "blocked"
    assert result.attempts == 3


def test_success_and_stale_evidence():
    task = Task("1", "fix", Risk.STANDARD)
    assert run(task, Coder(), Verifier(Evidence("abc", True, True, True, True))).status == "verified"
    assert run(task, Coder(), Verifier(Evidence("old", True, True, True, True))).status == "blocked"


def test_critical_approval():
    result = run(Task("1", "fix", Risk.CRITICAL), Coder(), Verifier(None))
    assert result.status == "approval_required"
    assert result.attempts == 0


def test_invalid_task_and_budget():
    with pytest.raises(ValueError):
        Task("", "fix", Risk.LOW)
    with pytest.raises(ValueError):
        run(Task("1", "fix", Risk.LOW), Coder(), Verifier(None), max_attempts=0)
