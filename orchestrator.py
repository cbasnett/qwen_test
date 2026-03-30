#!/usr/bin/env python3
"""
Automated Coding Orchestration Engine
=====================================

A standalone Python system that coordinates a team of AI-driven roles to:
- plan work
- break it into tasks
- implement code
- validate via QA
- manage GitHub workflows
- maintain documentation
- continuously improve via bug hunting

The system is designed to make weaker local models behave like a disciplined
engineering team through strict process enforcement.

Usage:
    python orchestrator.py --help
    python orchestrator.py --task <task_id>
    python orchestrator.py --status
"""

import argparse
import sys
from pathlib import Path

# Core modules (stub imports for skeleton)
from config import Config
from memory_bank import MemoryBank
from ollama_client import OllamaClient
from github_adapter import GitHubAdapter
from task_manager import TaskManager
from scheduler import Scheduler
from execution_coordinator import ExecutionCoordinator
from policy_engine import PolicyEngine
from cline_adapter import ClineAdapter
from roles.architect import Architect
from roles.qa import QA
from roles.implementer import Implementer
from roles.reviewer import Reviewer
from roles.bug_hunter import BugHunter
from roles.documentation import Documentation
from api_server import APIServer
from ui_server import UIServer
from cron_scheduler import CronScheduler


def main() -> int:
    """Main entry point for the orchestrator."""
    parser = argparse.ArgumentParser(
        description="Automated Coding Orchestration Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python orchestrator.py --help
    python orchestrator.py --task T-001
    python orchestrator.py --status
    python orchestrator.py --bug-hunt
        """
    )
    parser.add_argument(
        "--task",
        type=str,
        help="Task ID to execute (e.g., T-001)"
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Show current system status"
    )
    parser.add_argument(
        "--bug-hunt",
        action="store_true",
        help="Run opportunistic bug hunt"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config.yaml",
        help="Path to configuration file (default: config.yaml)"
    )
    parser.add_argument(
        "--memory-bank",
        type=str,
        default="memory-bank",
        help="Path to memory bank directory (default: memory-bank)"
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose output"
    )

    args = parser.parse_args()

    # Initialize configuration
    config = Config.load(args.config)

    # Initialize memory bank
    memory_bank = MemoryBank(args.memory_bank)

    # Initialize Ollama client
    ollama_client = OllamaClient(
        base_url=config.ollama_url,
        timeout=config.ollama_timeout
    )

    # Initialize GitHub adapter
    github_adapter = GitHubAdapter(
        adapter=config.github_adapter,
        timeout=config.github_timeout
    )

    # Initialize task manager
    task_manager = TaskManager(memory_bank)

    # Initialize scheduler
    scheduler = Scheduler(task_manager)

    # Initialize execution coordinator
    execution_coordinator = ExecutionCoordinator(memory_bank)

    # Initialize policy engine
    policy_engine = PolicyEngine()

    # Initialize Cline adapter
    cline_adapter = ClineAdapter(
        timeout=config.cline_timeout,
        log_dir=config.cline_log_dir
    )

    # Initialize roles
    architect = Architect(ollama_client, task_manager)
    qa = QA(ollama_client, task_manager)
    implementer = Implementer(ollama_client, cline_adapter, github_adapter, task_manager)
    reviewer = Reviewer(ollama_client, github_adapter, policy_engine, task_manager)
    bug_hunter = BugHunter(ollama_client, github_adapter, task_manager)
    documentation = Documentation(ollama_client, task_manager)

    # Initialize servers
    api_server = APIServer(task_manager, scheduler, execution_coordinator)
    ui_server = UIServer(task_manager, scheduler)

    # Initialize cron scheduler
    cron_scheduler = CronScheduler(
        bug_hunter=bug_hunter,
        scheduler=scheduler,
        task_manager=task_manager
    )

    # Handle commands
    if args.task:
        task_id = args.task
        task = task_manager.get_task(task_id)
        if task:
            execution_coordinator.execute_task(task)
        else:
            print(f"Task {task_id} not found", file=sys.stderr)
            return 1
    elif args.status:
        status = {
            "active_task": execution_coordinator.active_task,
            "pending_tasks": task_manager.get_pending_tasks(),
            "memory_bank": memory_bank.list_files()
        }
        print(f"Status: {status}")
    elif args.bug_hunt:
        bug_hunter.hunt_bugs()
    else:
        parser.print_help()

    return 0


if __name__ == "__main__":
    sys.exit(main())
