Here is your **clean, RooCode-friendly single-file design specification** for the **standalone automated coding engine**.

This is written as a **`design.md`** that RooCode can use as the authoritative blueprint to build the system.

---

# 📄 design.md

## Automated Coding Orchestration Engine

### Standalone Python System (Cline CLI + Ollama + GitHub)

---

# 1. Overview

This project defines a **standalone automated coding engine** implemented as a **single Python script**.

The system coordinates a team of AI-driven roles to:

* plan work
* break it into tasks
* implement code
* validate via QA
* manage GitHub workflows
* maintain documentation
* continuously improve via bug hunting

The system is designed to make **weaker local models behave like a disciplined engineering team**.

---

# 2. Core Characteristics

The system MUST:

* run as a **single Python script**
* expose a **web UI + API**
* support **multiple GitHub repositories**
* use **Ollama at `http://192.168.1.160:11434`**
* use:

  * `qwen3.5:9b` → planning, QA, review, bug hunting
  * `qwen3-coder:latest` → implementation
* use **Cline CLI** for repo interaction
* use **GitHub CLI (`gh`)** for Git operations
* enforce **one active model execution at a time**
* require **QA definition before implementation**
* require **QA + review + docs before merge**
* maintain a **persistent memory bank**
* perform **scheduled and idle bug hunts**

---

# 3. System Philosophy

## 3.1 Process over model strength

Quality is achieved through:

* strict task decomposition
* explicit acceptance criteria
* mandatory tests
* enforced review gates

---

## 3.2 Deterministic execution

The system MUST:

* operate via explicit states
* enforce a global execution lock
* avoid concurrent model execution

---

## 3.3 UI-first control

The user must be able to:

* create features
* monitor progress
* review changes
* approve decisions

without using Git directly.

---

# 4. Roles

All roles are internal to the system.

---

## 4.1 Architect

**Model:** qwen3.5:9b
**Execution:** direct Ollama

Responsibilities:

* convert requests into plans
* break work into atomic tasks
* define dependencies
* generate pseudocode
* define acceptance criteria

---

## 4.2 QA

**Model:** qwen3.5:9b
**Execution:** direct Ollama + optional Cline

Responsibilities:

* define tests BEFORE implementation
* review PRs
* enforce coverage and correctness

---

## 4.3 Implementer

**Model:** qwen3-coder:latest
**Execution:** Cline CLI

Responsibilities:

* implement one task at a time
* write/update tests
* follow constraints strictly
* create commits and PRs

---

## 4.4 Reviewer / Release Manager

**Model:** qwen3.5:9b

Responsibilities:

* validate merge readiness
* enforce policy
* approve/reject PRs
* merge via `gh`

---

## 4.5 Bug Hunter

**Model:** qwen3.5:9b
**Execution:** Cline CLI

Responsibilities:

* identify regressions
* inspect recent merges
* generate bug issues

---

## 4.6 Documentation

**Model:** qwen3.5:9b

Responsibilities:

* update changelog
* update docs
* record implementation notes

---

# 5. Architecture

The system is a **single Python file** with modular internal components.

---

## 5.1 Core Modules

```text
Config
OllamaClient
ClineAdapter
GitHubAdapter
TaskManager
Scheduler
ExecutionCoordinator
MemoryBank
PolicyEngine
APIServer
UIServer
```

---

## 5.2 Responsibilities

### Config

* loads config.yaml
* manages model mapping

---

### OllamaClient

* sends prompts
* handles retries/timeouts
* validates structured outputs

---

### ClineAdapter

* executes tasks via CLI
* runs with `--cwd`
* captures output/logs
* enforces timeout

---

### GitHubAdapter

* wraps `gh`
* manages issues, PRs, merges

---

### TaskManager

* manages task lifecycle
* handles dependencies
* stores state

---

### Scheduler

* selects next task
* prioritizes work
* triggers bug hunts

---

### ExecutionCoordinator

* enforces global lock
* dispatches roles
* handles retries/recovery

---

### MemoryBank

* persists project context
* updates after each step

---

### PolicyEngine

* enforces merge conditions
* validates task readiness

---

### API + UI

* provides control surface
* exposes system state

---

# 6. Execution Model

---

## 6.1 Global execution lock

Only ONE model-driven task may run:

```text
active_execution_lock
```

Includes:

* task id
* role
* timestamp
* TTL

---

## 6.2 Task lifecycle

```text
new
→ planned
→ qa_defined
→ ready_for_dev
→ in_progress
→ awaiting_checks
→ awaiting_qa
→ awaiting_review
→ awaiting_docs
→ awaiting_merge
→ done
```

---

## 6.3 Core workflow

### Step 1 — Intake

* create task
* optionally create GitHub issue

---

### Step 2 — Planning

* Architect generates plan + tasks

---

### Step 3 — QA Definition

* QA defines tests + acceptance criteria

---

### Step 4 — Implementation

* branch created
* Cline executes task
* commits created
* PR opened

---

### Step 5 — Checks

* run tests, lint, typecheck

---

### Step 6 — QA Review

* validate implementation

---

### Step 7 — Review

* validate architecture + policy

---

### Step 8 — Documentation

* update docs + changelog

---

### Step 9 — Merge

* merge via `gh`

---

### Step 10 — Memory Update

* update memory bank

---

### Step 11 — Loop

* move to next task

---

# 7. Memory Bank

---

## 7.1 Required files

```text
memory-bank/
  project.md
  architecture.md
  roadmap.md
  tasks.md
  progress.md
  decisions.md
  active_context.md
```

---

## 7.2 Usage

Memory is updated:

* after planning
* after QA
* after implementation
* after merge
* after bug hunt

---

# 8. GitHub Workflow

---

## 8.1 Branch naming

```text
feat/<issue>-slug
fix/<issue>-slug
docs/<issue>-slug
```

---

## 8.2 PR requirements

* linked issue
* summary
* acceptance coverage
* tests
* docs
* risk note
* rollback note

---

## 8.3 Merge conditions

Must pass:

* all checks
* QA approval
* review approval
* docs complete
* no blocking bugs

---

# 9. Scheduling

---

## 9.1 Priority order

1. in-progress tasks
2. merge-ready PRs
3. high-priority bugs
4. ready tasks
5. new tasks
6. scheduled bug hunts

---

## 9.2 Idle behavior

If no work:

* run bug hunt

---

# 10. Bug Hunting

---

## 10.1 Scheduled

* cron-based

---

## 10.2 Opportunistic

* when queue empty

---

## 10.3 Output

* bug report
* reproduction steps
* severity
* GitHub issue

---

# 11. Cline CLI Integration

---

## 11.1 Usage

```bash
cline --cwd <repo> "<task prompt>"
```

---

## 11.2 Responsibilities

* code editing
* file creation
* command execution
* test running

---

## 11.3 Constraints

* one execution at a time
* strict prompts
* bounded scope

---

# 12. Ollama Integration

---

## 12.1 Base URL

```text
http://192.168.1.160:11434
```

---

## 12.2 Models

* planning/QA/review → qwen3.5:9b
* implementation → qwen3-coder:latest

---

# 13. Data Model

---

## 13.1 Core entities

* repositories
* tasks
* executions
* artifacts
* pull_requests
* reviews
* test_runs
* decisions
* locks

---

# 14. Recovery Model

---

## 14.1 Heartbeat

Active execution must update heartbeat.

---

## 14.2 Stall detection

If expired:

* mark stalled
* reclaim lock
* retry or escalate

---

# 15. Security

---

## 15.1 Command safety

* restrict shell execution
* validate paths
* enforce repo boundaries

---

## 15.2 Secrets

* use env vars
* never store in repo

---

# 16. Deployment

---

## 16.1 Run

```bash
python orchestrator.py
```

---

## 16.2 Requirements

* Python 3.12
* git
* gh
* cline
* Ollama

---

# 17. Success Criteria

System is complete when:

1. runs as single Python script
2. manages multiple repos
3. enforces single execution
4. uses Ollama + Cline + gh
5. enforces QA before dev
6. enforces merge policy
7. supports UI control
8. runs bug hunts
9. maintains memory
10. operates continuously

---

# 18. Final Instruction for RooCode

When implementing this system:

* prioritize clarity over cleverness
* use explicit state transitions
* ensure recoverability
* ensure auditability
* enforce QA-first workflow
* avoid implicit behavior
* keep modules simple and testable