---
description: Bootstrap the project memory bank and produce an executable, QA-gated task plan for local-model development.
---

You are bootstrapping this repository for a mini local-model team.

Follow this sequence exactly:

1. Inspect repository structure and any existing docs, tests, and source code.
2. Create or refresh these files under memory-bank/ if missing or stale:
   - project.md
   - architecture.md
   - roadmap.md
   - tasks.md
   - progress.md
3. In project.md, capture:
   - project purpose
   - primary users or operators
   - constraints
   - local model and tooling assumptions
4. In architecture.md, capture:
   - current or target architecture
   - major components
   - data flow
   - integration points
   - technical risks
5. In roadmap.md, create phased delivery steps.
6. In tasks.md, produce a prioritized backlog of small tasks using the task template.
7. Every task must include acceptance criteria and required tests.
8. QA every created task definition before considering bootstrap complete:
   - identify ambiguity
   - split oversized tasks
   - add missing tests or edge cases
9. In progress.md, record:
   - bootstrap date
   - current status
   - top 3 recommended next tasks
   - key risks
10. Finish with a concise summary that states whether the repository is ready for /next-task.

Constraints:
- Keep tasks small enough for a single focused implementation pass.
- Do not include merge conflict markers or patch-like conflict text.
- Prefer clean final file content when writing files.
