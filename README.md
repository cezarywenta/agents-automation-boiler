# Copilot Engineering Platform v0.3.0

Shared local Docker ToolHub for GitHub Copilot, plus the original deterministic SDLC simulator. Real tools are distinct from simulation. Linux / WSL2, Docker Compose v2, Git, Python 3.11+ required. This is a trusted single-user development environment, not a security boundary between hostile projects.

## Quick start
```bash
cp .env.example .env # replace both example passwords
cp projects.example.json projects.local.json # edit absolute project paths
python -m venv .venv
.venv/bin/pip install -r toolhub/requirements.txt
mkdir -p state
 touch state/metrics
docker compose up -d --build
.venv/bin/python toolhub/runner.py my-java java
```
Copy `copilot/mcp.example.json` into VS Code user MCP settings (or workspace `.vscode/mcp.json`), replace both absolute paths. Copy `copilot/.github/` customizations into target repos, then use Copilot Agent mode. Example: “Implement the acceptance criteria in my-java, run engineering tool java, then trivy and gitleaks, report evidence.” Approve tool calls after inspection. Run `docker compose ps` to verify singleton workers.

## Interactive project dashboard
Open http://localhost:8080 after Compose startup, or run `python dashboard/server.py` locally without Docker. Select Live or Demo; filter by project, task, tool and date. Overview shows pass/fail trends, project comparisons and latency; Tasks & runs shows recorded evidence; Benchmarks groups repeated runs; Documentation displays platform Markdown and approved imported project documents.

Import an approved project document: `python dashboard/import_doc.py my-java architecture.md /absolute/path/to/architecture.md`. Task metadata can be registered by Copilot using `update_task`; actual executions are recorded by `run_engineering_tool`. Dashboard data is local, read-only, limited to the latest 10,000 runs. No production DORA, coverage or LLM usage metrics are inferred from tool exit codes.

## Dashboards
Grafana http://localhost:3000 (admin and configured password); Prometheus http://localhost:9090; SonarQube http://localhost:9000 (configure credentials, create projects and tokens). Export SONAR_TOKEN before launching VS Code / runner for native scans. Sonar configuration and coverage differ by language; see docs/copilot-toolhub.md.

## Benchmark
`python evals/tool_benchmark.py my-java java --repeat 3` measures real wall-clock execution including build; compare warm/cold runs separately. Existing simulator reports are illustrative, not Copilot benchmark results. For agent A/B use identical tasks, model, environment, budgets and hidden tests; record success, accepted PR cost and latency. See evals/README.md.

## Reference repositories
**[README – complete upstream repository catalogue](docs/README-REFERENCES.md)** lists the previously discussed agents, frameworks, tools, benchmarks and engineering guidance. [Reference mapping](docs/reference-repositories.md) explains how their patterns map to this implementation.

## Documentation
- docs/copilot-toolhub.md: architecture, security, language contracts, references, cloud limitations
- docs/reference-repositories.md: upstream projects and mapping
- docs/architecture.md: original SDLC simulator architecture
- docs/roadmap.md: future production integrations

## Verification and publishing
`pytest` runs local Python tests. Docker image pulls and real Copilot calls require a configured workstation. `bash scripts/publish.sh` creates a private GitHub repo using authenticated gh CLI (run from a fresh extracted directory). Existing GitHub CI covers Python simulator; target project CI must independently run language gates. No actual production CD is configured.

## Language fixtures and independent CI
See [examples](examples/README.md) for minimal Java/JUnit, .NET/xUnit and React/Vitest fixtures, and [CI templates](ci-templates/README.md) for target-repository GitHub Actions. React needs a generated lockfile before running `npm ci`. The fixtures and native CI have not been executed here.
