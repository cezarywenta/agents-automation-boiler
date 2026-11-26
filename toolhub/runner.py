"""Host-side fixed-command runner. Only trusted repositories may be registered."""
from __future__ import annotations
import argparse
import fcntl
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
import time
import hashlib
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from history import identifier, save_run

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "toolhub/catalog.json").read_text())
STATE = ROOT / "state"

def project_path(name: str) -> Path:
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", name):
        raise ValueError("Invalid project identifier")
    projects = json.loads((ROOT / "projects.local.json").read_text())
    return Path(projects[name]).resolve(strict=True)

def snapshot(path: Path) -> bytes:
    files = subprocess.check_output(["git", "-C", str(path), "ls-files", "-z", "--cached", "--others", "--exclude-standard"]).split(b"\0")
    data = io.BytesIO()
    total = 0
    with tarfile.open(fileobj=data, mode="w") as archive:
        for name in sorted(set(files)):
            if not name:
                continue
            rel = Path(os.fsdecode(name))
            file = path / rel
            if not file.exists():
                continue
            if rel.is_absolute() or ".." in rel.parts or file.resolve() != file or not file.is_file():
                raise ValueError(f"Unsupported path: {rel}")
            if any(part in {".env", ".git", "node_modules", "bin", "obj", "target"} or part.startswith(".env.") for part in rel.parts):
                continue
            total += file.stat().st_size
            if total > 100 * 1024 * 1024:
                raise ValueError("Snapshot exceeds 100 MiB")
            archive.add(file, arcname=str(rel), recursive=False)
    return data.getvalue()

def record(tool: str, ok: bool, seconds: float) -> None:
    STATE.mkdir(exist_ok=True)
    with (STATE / "metrics.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        db = STATE / "metrics.json"
        values = json.loads(db.read_text()) if db.exists() else {}
        row = values.setdefault(tool, {"passed": 0, "failed": 0, "seconds": 0.0})
        row["passed" if ok else "failed"] += 1
        row["seconds"] += seconds
        tmp = STATE / "metrics.json.tmp"
        tmp.write_text(json.dumps(values)); tmp.replace(db)
        lines = []
        for key, val in sorted(values.items()):
            for status in ("passed", "failed"):
                lines.append(f'toolhub_runs_total{{tool="{key}",status="{status}"}} {val[status]}')
            lines.append(f'toolhub_duration_seconds_sum{{tool="{key}"}} {val["seconds"]}')
        tmp = STATE / "metrics.tmp"
        tmp.write_text("\n".join(lines) + "\n"); tmp.replace(STATE / "metrics")

def run(project: str, tool: str, task: str = "unassigned", benchmark: str = "") -> dict:
    if tool not in CATALOG:
        raise ValueError("Unknown tool")
    identifier(task)
    if benchmark:
        identifier(benchmark)
    item = CATALOG[tool]
    data = snapshot(project_path(project))
    STATE.mkdir(exist_ok=True)
    with (STATE / (item["service"] + ".lock")).open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        cmd = ["docker", "compose", "exec", "-T"]
        if tool.startswith("sonar-"):
            if not os.environ.get("SONAR_TOKEN"):
                raise ValueError("Set SONAR_TOKEN in the host environment")
            cmd += ["-e", "SONAR_TOKEN", "-e", "SONAR_PROJECT_KEY=" + project]
        cmd += [item["service"], "sh", "/opt/toolhub/run.sh", item["command"]]
        started = time.monotonic()
        try:
            result = subprocess.run(cmd, cwd=ROOT, input=data, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=630, check=False)
            code, output = result.returncode, result.stdout.decode(errors="replace")[-20000:]
        except subprocess.TimeoutExpired:
            code, output = 124, "Host timeout; inspect worker before reuse"
        elapsed = time.monotonic() - started
        token = os.environ.get("SONAR_TOKEN")
        if token:
            output = output.replace(token, "[REDACTED]")
        record(tool, code == 0, elapsed)
        evidence = save_run(STATE, project, task, tool, hashlib.sha256(data).hexdigest(), code, elapsed, benchmark)
        return {**evidence, "output": output}

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("project"); parser.add_argument("tool", choices=CATALOG)
    parser.add_argument("--task", default="unassigned")
    args = parser.parse_args()
    result = run(args.project, args.tool, args.task)
    print(json.dumps(result, indent=2)); raise SystemExit(result["exit_code"])

if __name__ == "__main__":
    main()
