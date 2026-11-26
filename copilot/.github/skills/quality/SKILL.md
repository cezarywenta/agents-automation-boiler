---
name: quality
description: Verify Java, .NET and TypeScript changes using central engineering tools.
---
Identify the registered project and language. Run the corresponding build/test tool, then trivy and gitleaks, then the Sonar tool if configured. Report every exit code. Never interpret missing evidence as success.
