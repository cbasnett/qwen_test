#!/usr/bin/env bash
set -euo pipefail
TASK_ID="${1:-}"
TITLE="${2:-Work item}"
BODY_FILE="${3:-}"
if [[ -z "$TASK_ID" ]]; then
  echo "Usage: $0 TASK_ID [title] [body_file]" >&2
  exit 1
fi
pr_title="[$TASK_ID] $TITLE"
if [[ -n "$BODY_FILE" && -f "$BODY_FILE" ]]; then
  gh pr create --title "$pr_title" --body-file "$BODY_FILE"
else
  gh pr create --title "$pr_title" --body "Implements $TASK_ID"
fi
