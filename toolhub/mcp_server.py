from mcp.server.fastmcp import FastMCP
from runner import CATALOG, run, STATE, ROOT, project_path
from history import save_task, read_data
import json

mcp = FastMCP("Shared Engineering ToolHub")

@mcp.tool()
def list_engineering_tools() -> dict:
    """List centrally configured engineering commands. No arbitrary shell."""
    return CATALOG

@mcp.tool()
def run_engineering_tool(project: str, tool: str, task: str = "unassigned") -> dict:
    """Run a real tool for a registered trusted project; returns exit code and log excerpt."""
    return run(project, tool, task)

@mcp.tool()
def list_projects() -> list[str]:
    """List registered project identifiers (not local paths)."""
    return sorted(json.loads((ROOT / "projects.local.json").read_text()))

@mcp.tool()
def update_task(project: str, task: str, title: str, status: str) -> str:
    """Record agent-reported task metadata; not independent proof of completion."""
    project_path(project)
    save_task(STATE, project, task, title, status)
    return "Task metadata saved"

@mcp.tool()
def task_evidence(project: str, task: str) -> list[dict]:
    """Read actual recorded tool executions for a project task."""
    return [row for row in read_data(STATE)["runs"] if row["project"] == project and row["task"] == task]

if __name__ == "__main__":
    mcp.run(transport="stdio")
