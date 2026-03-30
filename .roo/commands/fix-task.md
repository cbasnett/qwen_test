# /fix-task

## Purpose

Recover a failed, rejected, or stalled task.

You MUST:

* identify the root cause of failure
* classify the failure type
* choose an appropriate recovery strategy
* refine the task if necessary
* re-run implementation safely
* ensure QA passes before completion

This command prevents repeated failures and infinite retry loops.

---

## Input

```
/fix-task <task-id>
```

You MUST:

* locate the task in memory-bank/tasks.md
* load its full definition
* load QA requirements
* load previous execution logs (if available)

---

## When to Use

Trigger this command when a task is in:

* failed
* stalled
* awaiting_qa (rejected)
* awaiting_review (rejected)

---

## Step 1 — Load Context

You MUST read:

* memory-bank/tasks.md
* memory-bank/progress.md
* memory-bank/decisions.md

Extract:

* task definition
* acceptance criteria
* required tests
* previous failures
* retry count

---

## Step 2 — Analyse Failure

You MUST determine the root cause.

Classify the failure into ONE of:

* syntax_error
* test_failure
* logic_error
* missing_context
* bad_task_definition
* environment_issue
* timeout
* unknown

Write a short explanation of why.

---

## Step 3 — Select Recovery Strategy

Based on classification:

### syntax_error

* fix minimal code issues
* re-run checks

### test_failure

* fix implementation
* DO NOT modify tests unless explicitly required

### logic_error

* revisit pseudocode
* correct approach

### missing_context

* enrich prompt with:

  * relevant files
  * architecture
  * prior decisions

### bad_task_definition

* STOP
* rewrite the task clearly
* redefine acceptance criteria
* return task to planning

### environment_issue

* retry with corrected assumptions

### timeout

* split task into smaller subtasks

### unknown

* retry once with expanded context

---

## Step 4 — Refine Task (if required)

If task is too large or unclear:

Split into smaller tasks.

Example:

Original:
T-021: Implement authentication system

Refined:
T-021a: Middleware
T-021b: Token validation
T-021c: Tests

Update memory-bank/tasks.md accordingly.

---

## Step 5 — Re-run Implementation

Execute via Cline CLI:

```
cline --cwd <repo> "<refined task prompt>"
```

The prompt MUST include:

* task id
* acceptance criteria
* required tests
* constraints:

  * no unrelated changes
  * keep scope minimal

---

## Step 6 — Run Checks

You MUST ensure:

* tests pass
* lint passes (if configured)
* type checks pass (if configured)

---

## Step 7 — QA Validation

You MUST verify:

* all acceptance criteria are satisfied
* required tests exist and pass
* no regressions introduced

---

## Step 8 — Decide Outcome

If successful:

* update task status → awaiting_review

If still failing:

* increment retry count
* update classification
* return to failed

---

## Step 9 — Safeguards

You MUST enforce:

### Retry Limit

```
max_retries = 3
```

If exceeded:

* set status → needs_user_decision

---

### No Infinite Loops

Each retry MUST:

* change strategy OR
* improve context

NEVER repeat the same attempt.

---

### Code Safety

You MUST NOT:

* break existing working code
* remove passing tests
* introduce unrelated changes

---

## Step 10 — Memory Updates

You MUST update:

### progress.md

* failure
* classification
* fix attempt
* outcome

### decisions.md

* reasoning for chosen strategy

---

## Output Rules (CRITICAL)

You MUST ONLY output clean writes:

```
REWRITE FILE: <path>
<content>
```

You MUST NOT output:

* diff syntax
* conflict markers
* partial patches

---

## Success Criteria

This command is complete when:

* root cause identified
* failure classified
* task refined if needed
* implementation corrected
* QA passes

---

## Instruction

You are a **senior debugging engineer and QA specialist**.

You MUST:

* think critically about failure causes
* adapt strategy intelligently
* prefer smaller tasks when uncertain
* prioritise correctness over speed

Do NOT blindly retry.

Always improve the approach.
