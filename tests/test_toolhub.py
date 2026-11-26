import importlib.util
from pathlib import Path
import subprocess
import tarfile
import io
import pytest

spec = importlib.util.spec_from_file_location("runner", Path(__file__).parents[1] / "toolhub/runner.py")
assert spec and spec.loader
runner = importlib.util.module_from_spec(spec); spec.loader.exec_module(runner)

def test_snapshot(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "a.txt").write_text("hello")
    (tmp_path / ".env").write_text("secret")
    with tarfile.open(fileobj=io.BytesIO(runner.snapshot(tmp_path))) as f:
        assert f.getnames() == ["a.txt"]

def test_unknown_tool():
    with pytest.raises(ValueError, match="Unknown tool"):
        runner.run("foo", "shell")

def test_metrics(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "STATE", tmp_path)
    runner.record("java", True, 2.0)
    runner.record("java", False, 3.0)
    assert 'toolhub_runs_total{tool="java",status="passed"} 1' in (tmp_path / "metrics").read_text()
    assert 'toolhub_duration_seconds_sum{tool="java"} 5.0' in (tmp_path / "metrics").read_text()
