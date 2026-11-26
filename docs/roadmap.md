# Implementation roadmap
1. Foundation: integrate OpenHands behind Coder; isolate in non-root ephemeral sandbox, restrict egress and credentials, enforce time/token budgets. Validate commit provenance.
2. Verification: run trusted tests in separate runner; retrieve Sonar, SAST, SCA and review evidence bound to commit. Add mutation, integration, contract and architecture tests. Protect workflows with CODEOWNERS and branch rules.
3. Orchestration: Temporal durable runs, idempotency, signed approval records, risk routing and Spec Kit acceptance criteria. Stop on error or budget exhaustion.
4. Delivery: build immutable image, SBOM (Syft), scan (Trivy), sign (Cosign), deploy via Argo CD/Rollouts; require SLO checks and tested rollback. No deployment credentials in coding sandbox.
5. Observability: OpenTelemetry traces, Prometheus/Grafana dashboards, Langfuse; redact sensitive inputs. Track DORA delivery metrics.
6. Benchmark baseline and variants before enabling autonomous merge. Pin dependencies and action commit SHAs, provision IaC, perform threat modeling.

Only the synchronous control flow, unit tests, example policy and CI configuration are included in v0.1. Integrations, production security and delivery remain to be implemented and validated.
