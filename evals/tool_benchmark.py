"""Actual tool latency benchmark; reports failures instead of hiding them."""
import argparse
import json
from pathlib import Path
import statistics
import sys
from uuid import uuid4
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "toolhub"))
from runner import run

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("project"); p.add_argument("tool"); p.add_argument("--repeat", type=int, default=3); p.add_argument("--task", default="benchmark"); a = p.parse_args()
    if not 1 <= a.repeat <= 30: p.error("repeat must be 1–30")
    batch = uuid4().hex
    results = [run(a.project, a.tool, a.task, batch) for _ in range(a.repeat)]
    print(json.dumps({"benchmark": batch, "runs": results, "pass_rate": sum(r["exit_code"] == 0 for r in results)/len(results), "median_seconds": statistics.median(r["seconds"] for r in results)}, indent=2))
    sys.exit(int(any(r["exit_code"] != 0 for r in results)))
