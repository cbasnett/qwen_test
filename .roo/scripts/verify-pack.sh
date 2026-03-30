#!/usr/bin/env bash
set -euo pipefail

required=(
  ".roomodes"
  ".roorules"
  ".roo/commands/bootstrap-project.md"
  ".roo/commands/next-task.md"
  ".roo/commands/implement-task.md"
  ".roo/commands/qa-task.md"
  ".roo/commands/ship-task.md"
  "memory-bank/project.md"
  "memory-bank/architecture.md"
  "memory-bank/roadmap.md"
  "memory-bank/tasks.md"
  "memory-bank/progress.md"
)

missing=0
for path in "${required[@]}"; do
  if [[ ! -e "$path" ]]; then
    echo "MISSING: $path"
    missing=1
  else
    echo "OK: $path"
  fi
done

echo
echo "Scanning for forbidden conflict markers..."
if grep -R -n -E '^(<<<<<<<|=======|>>>>>>>)' .roomodes .roorules .roo memory-bank 2>/dev/null; then
  echo "ERROR: conflict markers found"
  exit 2
else
  echo "OK: no conflict markers found"
fi

if [[ $missing -ne 0 ]]; then
  echo "Verification failed due to missing files"
  exit 1
fi

echo "Verification succeeded"
