# Project

## Purpose
Build a standalone automated coding engine as a single Python script that coordinates a team of AI-driven roles to plan, implement, validate, and ship software changes. The system makes weaker local models behave like a disciplined engineering team through strict process enforcement.

## Users / Operators
- **Primary**: Developers using VS Code with the orchestrator script
- **Secondary**: CI/CD pipelines, cron schedulers for bug hunts
- **Direct Control**: Via web UI/API endpoints

## Constraints
- **Local models only**: Ollama at `http://192.168.1.160:11434`
- **Model mapping**: `qwen3.5:9b` for planning/QA/review, `qwen3-coder:latest` for implementation
- **Single execution**: Only one model-driven task runs at a time
- **QA-first workflow**: Tests defined before implementation
- **Merge gates**: QA + review + docs required before merge
- **Python 3.12+**: Runtime requirement
- **Tooling**: `git`, `gh`, `cline` CLI must be installed and authenticated

## Assumptions
- Git and `gh` are installed and authenticated with GitHub
- The repository root is opened as the VS Code workspace
- Ollama is running and accessible at the configured endpoint
- Python 3.12+ is available in the PATH
- `cline` CLI is installed and configured for code editing tasks

## Goals
1. Run as a single Python script (`orchestrator.py`)
2. Manage multiple GitHub repositories
3. Enforce single execution (global lock)
4. Use Ollama + Cline + gh for all operations
5. Enforce QA before development
6. Enforce merge policy (QA + review + docs)
7. Support UI control for all operations
8. Run scheduled and opportunistic bug hunts
9. Maintain persistent memory bank
10. Operate continuously with recovery
