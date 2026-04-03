---
description: Perform strict QA review of a completed task before PR creation or merge.
---

Argument expected: task id, for example /qa-task T-012
Switch to Mini QA

Do this:
1. Read the task definition from memory-bank/tasks.md.
2. Inspect the implemented changes and tests.
3. Validate against every acceptance criterion.
4. Validate required tests exist and are appropriate.
5. Review for regressions, edge cases, and scope drift.
6. Check whether documentation or memory bank updates are sufficient.
7. Produce one of two outcomes:
   - APPROVED: include concise evidence
   - CHANGES REQUIRED: include an exact punch list
8. Update memory-bank/progress.md with the QA result.
9. If approved, recommend /ship-task <TASK_ID>.

## QA EXCEPTION: PYTHON DOCSTRINGS

Do NOT flag valid Python docstrings as markdown-formatting violations.

`"""` is valid in Python source files.
Only flag triple quotes in Roo markdown/control files such as `.roo/**`, `.roorules`, `.roomodes`, or Roo prompt/spec markdown.