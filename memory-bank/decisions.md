# Decisions

## Decision Log
Records of significant architectural and implementation decisions.

---

## D-001: Single Python File Architecture

**Date**: 2026-03-30

**Context**: The system must run as a single Python script for simplicity and portability.

**Decision**: All modules will be internal to `orchestrator.py` using class-based organization. No external packages beyond standard library and `pyyaml`.

**Rationale**:
- Simplifies deployment
- Reduces dependency surface
- Easier to understand and modify
- Works in restricted environments

**Alternatives Considered**:
- Separate module files: More complex deployment
- Package distribution: Overkill for single-script use case

**Status**: Approved

---

## D-002: Model Selection Strategy

**Date**: 2026-03-30

**Context**: Different tasks require different model capabilities.

**Decision**: 
- `qwen3.5:9b` for planning, QA, review, bug hunting (reasoning tasks)
- `qwen3-coder:latest` for implementation (code generation tasks)

**Rationale**:
- 9b model is sufficient for reasoning
- Coder model is optimized for code
- Cost-effective separation of concerns

**Alternatives Considered**:
- Single model for all tasks: Less efficient
- Larger models: Higher cost, slower

**Status**: Approved

---

## D-003: QA-First Workflow

**Date**: 2026-03-30

**Context**: Quality must be enforced through process.

**Decision**: Tests must be defined before implementation begins. Implementation tasks cannot start until QA has defined acceptance criteria and tests.

**Rationale**:
- Prevents rework
- Ensures testability
- Enforces quality standards
- Clear definition of done

**Alternatives Considered**:
- TDD with implementation first: May lead to over-engineering
- Post-implementation QA: Too late for fixes

**Status**: Approved

---

## D-004: Global Execution Lock

**Date**: 2026-03-30

**Context**: Only one model-driven task should run at a time.

**Decision**: Implement a file-based lock with heartbeat mechanism. Lock includes task ID, role, timestamp, and TTL. Expired locks are reclaimed.

**Rationale**:
- Prevents concurrent model execution
- Avoids resource contention
- Enables recovery from stalls
- Simple file-based implementation

**Alternatives Considered**:
- Database lock: Overkill, adds complexity
- In-memory lock: Not persistent across restarts

**Status**: Approved

---

## D-005: Memory Bank Persistence

**Date**: 2026-03-30

**Context**: Project context must be persisted across restarts.

**Decision**: Use file-based persistence in `memory-bank/` directory. Each entity (project, architecture, tasks, etc.) is a separate markdown file. Atomic writes prevent corruption.

**Rationale**:
- Simple and reliable
- Human-readable
- Git-friendly
- Easy to backup

**Alternatives Considered**:
- JSON: Less human-readable
- Database: Overkill, adds complexity
- In-memory: Not persistent

**Status**: Approved

---

## D-006: GitHub CLI Integration

**Date**: 2026-03-30

**Context**: Git operations must be performed via CLI.

**Decision**: Use `gh` CLI for all GitHub operations (issues, PRs, merges, branches). Commands are wrapped with error handling and output capture.

**Rationale**:
- Consistent with Cline CLI approach
- Works in CI/CD environments
- Scriptable
- Standard tooling

**Alternatives Considered**:
- GitHub API: More complex authentication
- Git Python library: Less feature-complete

**Status**: Approved

---

## D-007: Cline CLI for Code Tasks

**Date**: 2026-03-30

**Context**: Code editing tasks need a capable agent.

**Decision**: Use `cline` CLI with `--cwd` flag for all code editing tasks. Output and logs are captured for review. Timeout is enforced.

**Rationale**:
- Proven tool for code editing
- Works with VS Code
- Captures context
- Enforces safety constraints

**Alternatives Considered**:
- Direct file editing: Too simplistic
- Custom agent: Overkill

**Status**: Approved

---

## D-008: Task State Machine

**Date**: 2026-03-30

**Context**: Tasks need explicit state transitions.

**Decision**: Implement a linear state machine with explicit transitions:
`new → planned → qa_defined → ready_for_dev → in_progress → awaiting_checks → awaiting_qa → awaiting_review → awaiting_docs → awaiting_merge → done`

**Rationale**:
- Clear progress tracking
- Enforces workflow
- Easy to debug
- Audit trail

**Alternatives Considered**:
- Free-form states: Less structured
- State machine library: Adds dependency

**Status**: Approved

---

## D-009: Priority Ordering

**Date**: 2026-03-30

**Context**: Scheduler needs to select the right task.

**Decision**: Priority order:
1. In-progress tasks
2. Merge-ready PRs
3. High-priority bugs
4. Ready tasks
5. New tasks
6. Scheduled bug hunts

**Rationale**:
- Keeps work moving
- Addresses urgent issues
- Prevents starvation
- Balanced workload

**Alternatives Considered**:
- FIFO: May starve urgent tasks
- Random: Unpredictable

**Status**: Approved

---

## D-010: Branch Naming Convention

**Date**: 2026-03-30

**Context**: PRs need identifiable branches.

**Decision**: Branch names follow pattern: `<type>/<issue>-slug` where type is `feat`, `fix`, `docs`, `chore`.

**Rationale**:
- Clear purpose
- Issue-linked
- Convention-based
- Git-friendly

**Alternatives Considered**:
- Short names: Less informative
- Long names: Clunky

**Status**: Approved

---

## D-011: PR Requirements

**Date**: 2026-03-30

**Context**: PRs need metadata for review.

**Decision**: Every PR must include:
- Linked issue
- Summary
- Acceptance coverage
- Tests
- Docs
- Risk note
- Rollback note

**Rationale**:
- Complete context
- Clear review criteria
- Safety information
- Rollback plan

**Alternatives Considered**:
- Minimal PRs: Insufficient context
- External docs: Harder to review

**Status**: Approved

---

## D-012: Merge Conditions

**Date**: 2026-03-30

**Context**: PRs need gates before merge.

**Decision**: Merge requires:
- All checks pass
- QA approval
- Review approval
- Docs complete
- No blocking bugs

**Rationale**:
- Quality assurance
- Policy enforcement
- Risk mitigation
- Documentation

**Alternatives Considered**:
- Automatic merge: No quality control
- Manual merge only: Slow

**Status**: Approved

---

## D-013: Bug Hunt Triggers

**Date**: 2026-03-30

**Context**: Bugs need to be detected proactively.

**Decision**: Bug hunts run:
- Scheduled via cron
- Opportunistically when queue is empty
- After high-risk merges

**Rationale**:
- Proactive detection
- Utilizes idle time
- Risk-based
- Balanced workload

**Alternatives Considered**:
- Only scheduled: May miss issues
- Only opportunistic: Unpredictable

**Status**: Approved

---

## D-014: Timeout Configuration

**Date**: 2026-03-30

**Context**: Operations need timeouts to prevent hangs.

**Decision**: Default timeouts:
- Ollama requests: 60 seconds
- Cline tasks: 300 seconds
- Lock TTL: 300 seconds

**Rationale**:
- Reasonable defaults
- Allows complex operations
- Enables recovery
- Prevents hangs

**Alternatives Considered**:
- Longer timeouts: May hang
- Shorter timeouts: May fail valid operations

**Status**: Approved

---

## D-015: Logging Strategy

**Date**: 2026-03-30

**Context**: Operations need to be logged for debugging.

**Decision**: Use Python `logging` module with:
- INFO for normal operations
- WARNING for recoverable issues
- ERROR for failures
- DEBUG for detailed tracing

**Rationale**:
- Standard library
- Configurable levels
- Structured output
- Easy to filter

**Alternatives Considered**:
- External logger: Adds dependency
- Print statements: Not structured

**Status**: Approved

---

## Pending Decisions

### D-016: Error Escalation Policy

**Context**: How to handle unrecoverable errors.

**Options**:
1. Retry indefinitely with backoff
2. Retry 3 times then escalate
3. Retry until user intervention

**Recommended**: Option 2 with configurable retries.

**Status**: Pending

### D-017: UI Technology Stack

**Context**: Web UI for control surface.

**Options**:
1. Flask with HTML templates
2. FastAPI with HTML templates
3. Pure HTML/JS with API

**Recommended**: Option 1 for simplicity.

**Status**: Pending

### D-018: Cron Implementation

**Context**: Scheduled bug hunts.

**Options**:
1. Python `schedule` library
2. System cron jobs
3. Both

**Recommended**: Option 3 for flexibility.

**Status**: Pending
