#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
command -v gh >/dev/null
 gh auth status
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo 'Refusing to publish from an existing git repository' >&2; exit 1
fi
git init -b main
git add .
git commit -m 'Initial agentic engineering platform starter'
gh repo create agentic-engineering-platform --private --source=. --remote=origin --push
