#!/usr/bin/env bash
set -euo pipefail
TASK_ID="${1:-}"
SLUG="${2:-task}"
if [[ -z "$TASK_ID" ]]; then
  echo "Usage: $0 TASK_ID [slug]" >&2
  exit 1
fi
branch="${TASK_ID,,}-${SLUG// /-}"
git checkout -b "$branch"
echo "$branch"
