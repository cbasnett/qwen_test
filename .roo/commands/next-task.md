---
description: Select the next approved task, verify it is QA-ready, and prepare implementation context.
---

Use memory-bank/tasks.md and memory-bank/progress.md as the source of truth.
Switch to Mini Architect

Do this:
1. Identify the highest-priority incomplete task that is not blocked.
2. Verify the task is implementation-ready:
   - objective is clear
   - acceptance criteria are testable
   - required tests are listed
   - dependencies are satisfied
3. If the task is not ready, fix the task definition first and note that no implementation should start yet.
4. If it is ready, update progress.md with the selected task and implementation intent.
5. Output a compact execution brief containing:
   - task id and title
   - objective
   - likely affected files
   - acceptance criteria
   - required tests
   - constraints
6. End by recommending /implement-task <TASK_ID>.
If you can run /implement-task <TASK_ID> in a new command please do
