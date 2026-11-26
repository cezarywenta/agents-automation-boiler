# Architecture and research

```mermaid
flowchart TD
  I[Issue and acceptance criteria] --> P[Risk classification and specification]
  P --> A[Approval for critical tasks]
  A --> C[Isolated coding harness]
  C --> V[Independent verification]
  V -->|Failure within budget| C
  V -->|Pass| R[Protected pull request]
  R --> D[Build and signed artifact]
  D --> G[Canary deployment and SLO]
  G --> E[Evaluation and telemetry]
```

## Boundaries
Control plane owns state, policy and budgets. Execution plane owns untrusted coding tools and ephemeral sandboxes. Verification plane owns immutable test inputs, checks and signed evidence. Production delivery is a separate privileged identity. The core in this starter is synchronous; durable Temporal state, identity-backed approvals and signed evidence are future integrations, not implemented guarantees.

## Reference repositories
| Project | Purpose |
|---|---|
| [OpenHands SDK](https://github.com/OpenHands/software-agent-sdk) | Coding harness candidate |
| [mini-SWE-agent](https://github.com/SWE-agent/mini-swe-agent) | Baseline |
| [GitHub Spec Kit](https://github.com/github/spec-kit) | Specifications and plans |
| [GitHub Agentic Workflows](https://github.com/github/gh-aw) | Agent workflow integration |
| [Google Agent Starter Pack](https://github.com/GoogleCloudPlatform/agent-starter-pack) | Production agent deployment patterns |
| [Google ADK](https://github.com/google/adk-python) | Agent tooling |
| [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) | Workflow patterns |
| [SonarQube MCP](https://github.com/SonarSource/sonarqube-mcp-server) | Quality feedback |
| [Temporal](https://github.com/temporalio/temporal) | Durable orchestration |
| [OpenTelemetry Collector](https://github.com/open-telemetry/opentelemetry-collector) | Telemetry |
| [Argo CD](https://github.com/argoproj/argo-cd) | GitOps |

Public reference patterns are not proof of internal Google/Microsoft architecture or superior benchmark performance. Measure alternatives on identical tasks, models and budgets.

Quality targets: 80% new-code coverage, <=3% duplication, zero new confirmed vulnerabilities; independent review and tests are hard gates. Configure these externally in SonarQube and branch protection. Prefer Google engineering practices (https://google.github.io/eng-practices/) and SRE guidance (https://sre.google/books/).
