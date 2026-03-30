#!/usr/bin/env bash
set -euo pipefail
PR_REF="${1:-}"
if [[ -z "$PR_REF" ]]; then
  gh pr merge --squash --delete-branch
else
  gh pr merge "$PR_REF" --squash --delete-branch
fi
