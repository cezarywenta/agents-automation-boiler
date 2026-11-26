# Shared Copilot ToolHub

```mermaid
flowchart TD
  A[Copilot Agent in VS Code] --> B[Local MCP stdio]
  B --> C[Allowlisted host runner]
  C --> D[Git working tree snapshot]
  C --> E[Singleton Docker workers]
  D --> E
  E --> F[Maven / Gradle / dotnet / npm / Playwright]
  E --> G[Trivy / Gitleaks / SonarScanner]
  G --> H[SonarQube + PostgreSQL]
  E --> I[Exit codes and bounded logs]
  I --> B
  I --> J[Persistent aggregate metrics]
  J --> K[Prometheus]
  K --> L[Grafana]
```

One Compose project per workstation, one running container per worker service, no Docker socket in containers. Java and Java Sonar share Maven; .NET and .NET Sonar share the SDK. Host locks serialize each worker across projects. A fresh temporary workspace receives a snapshot of tracked and nonignored files (including uncommitted edits); no project volume is shared. This is a **trusted developer workstation** design, not a hostile multi-tenant sandbox: builds can run arbitrary dependency or project scripts, network is available, shared worker processes and /tmp persist, and a malicious build could leave processes or affect subsequent jobs. Separate trust domains with isolated disposable workers in CI; never expose production tokens. No production deployment access. Sonar token must be project-scoped, passed from host environment; do not enable automatic tool approval. Do not register projects containing sensitive tracked files. Outputs are diagnostic only; independent CI must verify the actual commit.

## Language contracts
Java Maven: pom.xml, JUnit, JaCoCo configured by project; Gradle: build.gradle, JUnit and JaCoCo configured by project. .NET 8: solution or single project in root, test SDK, xUnit/NUnit/MSTest; configure Coverlet and Sonar coverage report paths in each project. TypeScript/React: package-lock.json and scripts lint, typecheck, test (non-watch), build; configure ESLint, tsc, Vitest/Jest and LCOV. Playwright: lockfile with Playwright matching the container image, tests configured with webServer if needed. Sonar TS: sonar-project.properties with project key and LCOV path; run coverage in the scanner job or provide report before scanning (the npm worker's temporary outputs are not transferred). Sonar Maven: configure project key and JaCoCo. .NET scanner uses registered project ID as key; configure coverage separately. Sonar analysis in snapshot lacks git history; SCM/blame and PR analysis require separate CI checkout. Java Gradle Sonar integration is not supplied. No native Windows runner; use Linux/WSL2. Docker host resources and Sonar vm.max_map_count prerequisites apply.

## References
- https://code.visualstudio.com/docs/agent-customization/mcp-servers — MCP configuration and tools
- https://code.visualstudio.com/docs/agent-customization/agent-plugins — packaging customizations
- https://github.com/github/awesome-copilot — agents, skills, instructions
- https://github.com/github/spec-kit — specification-driven workflow
- https://github.com/sonarsource/sonar-scanning-examples — native scanners
- https://github.com/microsoft/playwright — browser tests
- https://github.com/google/eng-practices — review standards
- See reference-repositories.md for agent harness and SDLC reference mapping. Copilot replaces the coding harness in this implementation; OpenHands and mini-SWE-agent are benchmark comparators, not runtime dependencies.

## Cloud Copilot
Local stdio MCP cannot be accessed by GitHub cloud agent. A remote authenticated gateway or isolated cloud runner is required; do not expose this local runner directly. The supplied agent/skill files are portable customizations, not a packaged marketplace plugin. See https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/configure-mcp-servers.

## Project dashboard data architecture

```mermaid
flowchart LR
  A[Copilot task metadata] --> D[(Local SQLite)]
  B[Docker tool exit code and duration] --> D
  C[Approved Markdown import] --> D
  D --> E[Read-only dashboard API]
  E --> F[Project / task / tool filters]
  F --> G[Charts and execution history]
  F --> H[Benchmark comparison]
  F --> I[Documentation library]
  B --> J[Prometheus counters]
  J --> K[Grafana]
```

Run `python dashboard/server.py` for the local dashboard, or use the Compose service at port 8080. The demo dataset is explicitly synthetic. Task metadata is self-reported; tool exit codes are evidence, not independent release authorization. No raw source or stdout is persisted. Documentation imports require deliberate review. Only trusted local users should access these services.
