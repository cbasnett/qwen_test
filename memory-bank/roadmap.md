# Roadmap

## Phase 1: Bootstrap & Core Infrastructure
**Goal**: Establish foundation and create first approved backlog

### Tasks
- [ ] Create `orchestrator.py` skeleton with module imports
- [ ] Implement `Config` class for loading `config.yaml`
- [ ] Implement `MemoryBank` class for file persistence
- [ ] Implement `OllamaClient` with retry logic
- [ ] Implement `GitHubAdapter` for basic `gh` commands
- [ ] Create `config.yaml` template
- [ ] Create `memory-bank/decisions.md` and `memory-bank/active_context.md`
- [ ] Implement basic task creation via API/UI
- [ ] QA: Verify all components initialize correctly

## Phase 2: Task Management & Execution
**Goal**: Implement full task lifecycle management

### Tasks
- [ ] Implement `TaskManager` with state transitions
- [ ] Implement `Scheduler` with priority ordering
- [ ] Implement `ExecutionCoordinator` with global lock
- [ ] Implement `ClineAdapter` for code tasks
- [ ] Create task intake API endpoint
- [ ] Create task status API endpoint
- [ ] Implement task state persistence
- [ ] QA: Verify task lifecycle works end-to-end

## Phase 3: AI Role Integration
**Goal**: Connect all AI roles to Ollama

### Tasks
- [ ] Implement `Architect` role (planning)
- [ ] Implement `QA` role (test definition)
- [ ] Implement `Implementer` role (code tasks)
- [ ] Implement `Reviewer` role (merge approval)
- [ ] Implement `BugHunter` role (regression detection)
- [ ] Implement `Documentation` role (docs updates)
- [ ] Create role dispatch logic
- [ ] QA: Verify each role produces expected outputs

## Phase 4: GitHub Workflow Integration
**Goal**: Full GitHub integration for PRs and merges

### Tasks
- [ ] Implement branch creation via `gh`
- [ ] Implement PR creation with metadata
- [ ] Implement check execution (tests, lint, typecheck)
- [ ] Implement PR review via `gh`
- [ ] Implement PR merge via `gh`
- [ ] Implement rollback notes in PRs
- [ ] QA: Verify full PR workflow end-to-end

## Phase 5: UI & API
**Goal**: Complete control surface

### Tasks
- [ ] Implement `APIServer` with REST endpoints
- [ ] Implement `UIServer` with web interface
- [ ] Create task list view
- [ ] Create task detail view
- [ ] Create progress dashboard
- [ ] Create approval controls
- [ ] QA: Verify UI controls all operations

## Phase 6: Scheduling & Bug Hunts
**Goal**: Automated background operations

### Tasks
- [ ] Implement cron-based scheduler
- [ ] Implement opportunistic bug hunt trigger
- [ ] Implement bug report generation
- [ ] Implement severity classification
- [ ] Create GitHub issue for bugs
- [ ] QA: Verify bug hunts run correctly

## Phase 7: Hardening & Release
**Goal**: Production readiness

### Tasks
- [ ] Add comprehensive logging
- [ ] Add metrics collection
- [ ] Add health check endpoints
- [ ] Add configuration validation
- [ ] Add error recovery tests
- [ ] Document deployment procedures
- [ ] Create release checklist
- [ ] QA: All tests passing, documentation complete

## Success Criteria
System is complete when:
1. Runs as single Python script
2. Manages multiple repos
3. Enforces single execution
4. Uses Ollama + Cline + gh
5. Enforces QA before dev
6. Enforces merge policy
7. Supports UI control
8. Runs bug hunts
9. Maintains memory
10. Operates continuously
