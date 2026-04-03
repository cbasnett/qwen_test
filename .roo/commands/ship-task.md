---
description: Create commit and PR with gh, then merge if QA-approved and checks pass.
---

Argument expected: task id, for example /ship-task T-012
Switch to Mini Release Manager
Do this:
1. Confirm the task has a QA-approved state recorded in memory-bank/progress.md.
2. Create a concise commit tied to the task id.
3. Create a PR with gh using the helper scripts if available.
4. Review PR summary for completeness:
   - task id
   - what changed
   - validation run
   - risks
5. If the branch is approved and checks are green, merge with gh.
6. Mark the task shipped in memory-bank/tasks.md and progress.md.
7. Recommend /next-task.

Do not merge work that lacks QA approval.
