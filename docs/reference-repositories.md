# Reference implementations and simulation boundaries

This project is an independently authored offline simulator, not a fork or an implementation of the internals of Google or Microsoft. No upstream code is vendored. Links are research entry points; consult upstream documentation and licenses before integration. The simulator makes no benchmark superiority claim.

| Upstream | Pattern represented | Local representation | Real integration next step |
|---|---|---|---|
| [OpenHands SDK](https://github.com/OpenHands/software-agent-sdk) | Coding harness and tools | agent.implement, sandbox.allocate | Implement Coder port using SDK and isolated workers |
| [mini-SWE-agent](https://github.com/SWE-agent/mini-swe-agent) | Minimal baseline | single deterministic fixture agent | Run identical held-out tasks with actual harness |
| [OpenHands benchmarks](https://github.com/OpenHands/benchmarks) | Evaluation | scenario suite | Execute real benchmark environments |
| [Google Agent Starter Pack](https://github.com/GoogleCloudPlatform/agent-starter-pack) | Deployment and evaluation templates | CI/CD stages, feedback | Adapt IaC and deployment to chosen cloud |
| [Google ADK](https://github.com/google/adk-python) | Agent tools and orchestration | planning and tool events | Implement ADK adapter if needed |
| [Gemini CLI](https://github.com/google-gemini/gemini-cli) | Coding harness | candidate generation | Add separately sandboxed CLI adapter |
| [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) | Agent workflows | deterministic stages | Evaluate framework workflow adapter |
| [GitHub Spec Kit](https://github.com/github/spec-kit) | Constitution, specify, plan, tasks | spec.constitution, spec.plan | Generate and validate real spec artifacts |
| [GitHub Agentic Workflows](https://github.com/github/gh-aw) | Agent execution in CI | CI and PR events | Configure restricted workflow and safe outputs |
| [OpenAI Codex](https://github.com/openai/codex) | Coding harness | candidate generation | Add isolated CLI adapter |
| [Google Engineering Practices](https://google.github.io/eng-practices/) | Code review | verify.review | Require independent review evidence |
| [Google SRE](https://sre.google/books/) | SLO and feedback | sre.slo, sre.feedback | Connect actual telemetry and alerts |
| [Temporal](https://github.com/temporalio/temporal) | Durable execution | ordered state transitions | Persist workflows and retry state |
| [SonarQube MCP](https://github.com/SonarSource/sonarqube-mcp-server) | Code quality feedback | verify.sonarqube | Connect read-only MCP and trusted scanner |
| [OPA](https://github.com/open-policy-agent/opa) | Policy enforcement | policy.quality_gate | External policy engine with signed rules |
| [OpenTelemetry Collector](https://github.com/open-telemetry/opentelemetry-collector) | Trace correlation | JSON events with trace ID | Emit OTLP spans and metrics |
| [Langfuse](https://github.com/langfuse/langfuse) | Agent telemetry | event reports | Connect redacted model usage traces |
| [Argo CD](https://github.com/argoproj/argo-cd) / [Argo Rollouts](https://github.com/argoproj/argo-rollouts) | GitOps and progressive delivery | staging, canary, promote, rollback | Deploy immutable signed artifacts |
| [Playwright](https://github.com/microsoft/playwright) / [Testcontainers](https://github.com/testcontainers/testcontainers-java) | Independent tests | verification events | Run against real services |
| [Cosign](https://github.com/sigstore/cosign) | Artifact signing | ci.sign | Verify real artifact provenance |
| [Trivy](https://github.com/aquasecurity/trivy) / [Gitleaks](https://github.com/gitleaks/gitleaks) | Security | SCA and secrets checks | Run scanners in protected CI |

## Additional research backlog

Evaluate Google agents-cli, Microsoft Agent Governance Toolkit, GitHub awesome-copilot, Microsoft agent-forge, Google ADK recipes, LangGraph, Phoenix, promptfoo, Terraform, CodeQL, Syft, Pact and k6. Their compatibility, current APIs and repository availability are not validated by this offline simulator. Do not infer that a simulated event is equivalent to an upstream implementation.

## Evaluation

Use fixed task sets, identical model and budgets, independent hidden tests and repeated runs. Compare baseline harness, spec-driven harness, independent verification and adaptive routing. Report pass@1, cost per accepted PR, latency, regression and policy violation rate; measure DORA from actual delivery events. Fixture scenario outcomes are correctness tests of orchestration, not SWE-bench performance.
