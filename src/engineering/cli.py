"""Local demonstration only; no real agent, verification or publishing."""
import argparse
import json
from dataclasses import asdict

from engineering.core import Evidence, Risk, Task, run


class DemoCoder:
    def implement(self, task: Task, feedback: Evidence | None) -> str:
        return "demo-revision"


class DemoVerifier:
    def verify(self, task: Task, revision: str) -> Evidence:
        return Evidence(revision, True, True, True, True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulated orchestration; no real checks")
    parser.add_argument("--risk", choices=[r.value for r in Risk], default="standard")
    args = parser.parse_args()
    result = run(Task("demo", "Demonstrate control flow", Risk(args.risk)),
                 DemoCoder(), DemoVerifier())
    print(json.dumps({"simulation": True, **asdict(result)}))
