---
description: Implement one approved task with tests and a clean local validation pass.
---

Argument expected: task id, for example /implement-task T-012
Switch to Mini Implementor

Do this:
1. Read the specified task from memory-bank/tasks.md.
2. Confirm the task is approved and implementation-ready.
3. Create or switch to a task branch using the helper scripts if available.
4. Implement only the scoped change.
5. Add or update tests required by the task.
6. Run the smallest relevant validation commands.
7. Update memory-bank/progress.md with:
   - task status
   - branch name
   - validation commands executed
   - notable risks or follow-ups
8. Summarize:
   - files changed
   - tests run
   - outcome
9. End by recommending /qa-task <TASK_ID>.

Constraints:
- No unrelated refactors.
- No merge conflict markers.
- Keep edits small and explainable.
