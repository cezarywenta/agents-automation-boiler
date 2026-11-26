# Offline simulation

Run `PYTHONPATH=src python -m engineering.simcli --suite reports` from the root. Each report contains a deterministic trace identifier, ordered events, revision hashes, outcome and metrics. No credentials, network, LLM, container, scanner, GitHub PR or deployment is required. All external service behavior is modeled by deterministic fixtures; test and security event values are synthetic, not actual scanner findings.

```mermaid
flowchart TD
  S[Specification and context] --> P[Plan and policy]
  P --> A{Approval required?}
  A -->|Missing| B[Blocked]
  A -->|Satisfied| C[Candidate generation]
  C --> V{Independent evidence and quality gates}
  V -->|Fail and budget remains| C
  V -->|Budget exhausted| B
  V -->|Pass| R[PR and CI build, SBOM, signing]
  R --> D[Staging and canary]
  D --> H{SLO healthy?}
  H -->|No| X[Rollback]
  H -->|Yes| Y[Promote and feedback]
```

| Scenario | Expected terminal state |
|---|---|
| happy | deployed |
| repair | deployed after two attempts |
| security | blocked after bounded attempts |
| stale | blocked because evidence is not revision-bound |
| approval | approval_required before execution |
| approval with --approve | deployed (simulated approval only) |
| rollback | rolled_back; baseline retained |

## Trust boundary

The simulated candidate is a fixed Python addition fixture, not real LLM output. The simulator never executes arbitrary code. Tests check orchestration outcomes and invariants. The independent verifier in `core.py` is an injectable port; actual verification, identities, sandbox isolation and deployment must be provided by trusted adapters before production use. The JSON trace identifier is a deterministic scenario fingerprint, not a unique production run ID. Coverage from pytest measures local Python code, not fixture candidate coverage. Synthetic latency, coverage and SLO values must not be interpreted as measured production metrics.
