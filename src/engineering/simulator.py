"""Reproducible offline SDLC simulation. No external services are contacted."""
from dataclasses import asdict, dataclass, field
from enum import Enum
import hashlib
import json
from pathlib import Path
from typing import Any


class Scenario(str, Enum):
    HAPPY = "happy"
    REPAIR = "repair"
    SECURITY = "security"
    APPROVAL = "approval"
    ROLLBACK = "rollback"
    STALE = "stale"


@dataclass(frozen=True)
class Event:
    sequence: int
    trace_id: str
    stage: str
    status: str
    detail: dict[str, Any]


@dataclass
class Simulation:
    scenario: Scenario
    approved: bool = False
    budget: int = 3
    events: list[Event] = field(default_factory=list, init=False)
    attempts: int = field(default=0, init=False)
    candidate: str = field(default="", init=False)
    deployed: str = field(default="baseline", init=False)
    previous: str = field(default="baseline", init=False)
    trace_id: str = field(default="", init=False)

    def emit(self, stage: str, status: str = "pass", **detail: Any) -> None:
        self.events.append(Event(len(self.events) + 1, self.trace_id, stage, status, detail))

    def run(self) -> dict[str, Any]:
        if self.events:
            raise ValueError("Use a fresh simulation for each run")
        if not 1 <= self.budget <= 5:
            raise ValueError("Budget must be 1..5")
        self.trace_id = hashlib.sha256(
            f"{self.scenario.value}:{self.approved}:{self.budget}".encode()
        ).hexdigest()[:32]
        self.emit("spec.constitution", criteria=["add returns sum", "no new vulnerabilities"])
        self.emit("context.retrieve", sources=["AGENTS.md", "ADR", "AST"])
        self.emit("spec.plan", tasks=["implement add", "verify independently"])
        self.emit("policy.route", risk="critical" if self.scenario is Scenario.APPROVAL else "standard")
        if self.scenario is Scenario.APPROVAL and not self.approved:
            self.emit("policy.human_approval", "blocked")
            return self.report("approval_required")
        if self.scenario is Scenario.APPROVAL:
            self.emit("policy.human_approval", "pass", simulated=True)
        for attempt in range(1, self.budget + 1):
            self.attempts = attempt
            self.emit("sandbox.allocate", isolation="simulated", attempt=attempt)
            buggy = self.scenario is Scenario.REPAIR and attempt == 1
            source = "def add(a: int, b: int) -> int:\n    return a " + ("-" if buggy else "+") + " b\n"
            self.candidate = hashlib.sha256(source.encode()).hexdigest()
            self.emit("agent.implement", revision=self.candidate, source=source, attempt=attempt)
            # Fixed fixture only; never execute model-generated or user-provided code.
            actual = (2 - 3) if buggy else (2 + 3)
            tests = actual == 5
            security = self.scenario is not Scenario.SECURITY
            evidence_revision = "stale" if self.scenario is Scenario.STALE else self.candidate
            checks = {"unit": tests, "integration": tests, "contract": tests,
                      "e2e": tests, "mutation": tests, "architecture": True,
                      "sonarqube": tests, "sast": security, "sca": security,
                      "secrets": True, "review": tests, "revision_binding": evidence_revision == self.candidate}
            for name, passed in checks.items():
                self.emit(f"verify.{name}", "pass" if passed else "fail", revision=evidence_revision)
            if all(checks.values()):
                self.emit("policy.quality_gate", revision=self.candidate, coverage=100, duplication=0)
                break
            self.emit("policy.quality_gate", "fail", failed=[k for k,v in checks.items() if not v])
            if attempt == self.budget:
                return self.report("blocked")
            self.emit("agent.repair", attempt=attempt)
        self.emit("pr.review", revision=self.candidate)
        self.emit("ci.build", digest=self.candidate)
        self.emit("ci.sbom", format="CycloneDX", simulated=True)
        self.emit("ci.sign", digest=self.candidate, simulated=True)
        self.emit("cd.staging", digest=self.candidate)
        self.emit("cd.canary", traffic_percent=10)
        healthy = self.scenario is not Scenario.ROLLBACK
        self.emit("sre.slo", "pass" if healthy else "fail", error_rate=0.001 if healthy else 0.15,
                  threshold=0.01, latency_p95_ms=120 if healthy else 900)
        if not healthy:
            self.deployed = self.previous
            self.emit("cd.rollback", digest=self.deployed)
            return self.report("rolled_back")
        self.deployed = self.candidate
        self.emit("cd.promote", digest=self.deployed)
        self.emit("sre.feedback", action="retain evidence for regression dataset")
        return self.report("deployed")

    def report(self, status: str) -> dict[str, Any]:
        return {"mode": "simulation", "scenario": self.scenario.value, "status": status,
                "trace_id": self.trace_id, "candidate": self.candidate, "deployed": self.deployed,
                "metrics": {"attempts": self.attempts, "first_pass_ci": self.attempts == 1 and status in {"deployed", "rolled_back"},
                            "accepted": status == "deployed", "rollback": status == "rolled_back",
                            "event_count": len(self.events)}, "events": [asdict(e) for e in self.events]}


def suite(output: Path) -> list[dict[str, Any]]:
    output.mkdir(parents=True, exist_ok=True)
    reports = [Simulation(s).run() for s in Scenario] + [Simulation(Scenario.APPROVAL, approved=True).run()]
    for report in reports:
        suffix = "-approved" if report["scenario"] == "approval" and report["status"] == "deployed" else ""
        (output / f"{report['scenario']}{suffix}.json").write_text(json.dumps(report, indent=2) + "\n")
    return reports
