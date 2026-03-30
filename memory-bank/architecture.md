# Architecture

## Current State
Repository is bootstrapped with memory bank files. No implementation code exists yet.

## Target State
A single Python script (`orchestrator.py`) with modular internal components that:
- Exposes a web UI and REST API
- Coordinates AI roles via Ollama and Cline CLI
- Manages task lifecycle with explicit state transitions
- Enforces global execution lock
- Maintains persistent memory bank
- Supports multiple GitHub repositories

## Components

### Core Modules
| Module | Responsibility |
|--------|----------------|
| `Config` | Loads `config.yaml`, manages model mapping |
| `OllamaClient` | Sends prompts, handles retries/timeouts, validates outputs |
| `ClineAdapter` | Executes tasks via CLI, captures output/logs, enforces timeout |
| `GitHubAdapter` | Wraps `gh` for issues, PRs, merges |
| `TaskManager` | Manages task lifecycle, handles dependencies, stores state |
| `Scheduler` | Selects next task, prioritizes work, triggers bug hunts |
| `ExecutionCoordinator` | Enforces global lock, dispatches roles, handles recovery |
| `MemoryBank` | Persists project context, updates after each step |
| `PolicyEngine` | Enforces merge conditions, validates task readiness |
| `APIServer` | Exposes REST API endpoints |
| `UIServer` | Provides web UI control surface |

### Data Flow
```
User Request → APIServer/UIServer → ExecutionCoordinator
                                              ↓
                                    PolicyEngine (validate)
                                              ↓
                                    TaskManager (create/update)
                                              ↓
                                    Scheduler (select next)
                                              ↓
                                    OllamaClient / ClineAdapter
                                              ↓
                                    GitHubAdapter (git ops)
                                              ↓
                                    MemoryBank (persist)
                                              ↓
                                    APIServer/UIServer (response)
```

### Integration Points
- **Ollama**: `http://192.168.1.160:11434/v1/chat/completions`
- **GitHub CLI**: `gh` commands for repo operations
- **Cline CLI**: `cline --cwd <repo> "<prompt>"` for code tasks
- **Shell**: Restricted command execution with path validation

### Technical Risks
1. **Ollama connectivity**: Network issues or model unavailability
2. **Cline CLI failures**: Code editing may fail on complex changes
3. **GitHub API rate limits**: May require backoff strategies
4. **Task stalling**: Need heartbeat monitoring and recovery
5. **State corruption**: Memory bank must be resilient to crashes
6. **Concurrent access**: Global lock must prevent race conditions

## State Machine
```
new → planned → qa_defined → ready_for_dev → in_progress
                                              ↓
                                    awaiting_checks → awaiting_qa
                                              ↓
                                    awaiting_review → awaiting_docs
                                              ↓
                                    awaiting_merge → done
```

## Recovery Model
- **Heartbeat**: Active execution updates timestamp
- **Stall detection**: Expired locks are reclaimed
- **Retry logic**: Failed operations retry with backoff
- **Escalation**: Stalled tasks can be escalated to user
