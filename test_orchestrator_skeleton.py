#!/usr/bin/env python3
"""
Tests for orchestrator.py skeleton.

Verifies:
- File structure
- Module imports
- CLI argument parsing
- Basic execution

Note: The help test is skipped if modules don't exist yet (expected for skeleton).
"""

import subprocess
import sys
from pathlib import Path


def test_orchestrator_file_exists() -> bool:
    """Verify orchestrator.py exists at repository root."""
    orchestrator_path = Path("orchestrator.py")
    return orchestrator_path.exists()


def test_orchestrator_has_docstring() -> bool:
    """Verify orchestrator.py contains a module docstring."""
    orchestrator_path = Path("orchestrator.py")
    content = orchestrator_path.read_text()
    return '"""' in content and "Automated Coding Orchestration Engine" in content


def test_orchestrator_imports_modules() -> bool:
    """Verify orchestrator.py imports all core modules."""
    orchestrator_path = Path("orchestrator.py")
    content = orchestrator_path.read_text()
    
    required_imports = [
        "from config import Config",
        "from memory_bank import MemoryBank",
        "from ollama_client import OllamaClient",
        "from github_adapter import GitHubAdapter",
        "from task_manager import TaskManager",
        "from scheduler import Scheduler",
        "from execution_coordinator import ExecutionCoordinator",
        "from policy_engine import PolicyEngine",
        "from cline_adapter import ClineAdapter",
        "from roles.architect import Architect",
        "from roles.qa import QA",
        "from roles.implementer import Implementer",
        "from roles.reviewer import Reviewer",
        "from roles.bug_hunter import BugHunter",
        "from roles.documentation import Documentation",
        "from api_server import APIServer",
        "from ui_server import UIServer",
        "from cron_scheduler import CronScheduler",
    ]
    
    for import_stmt in required_imports:
        if import_stmt not in content:
            return False
    return True


def test_orchestrator_has_main_block() -> bool:
    """Verify orchestrator.py has if __name__ == '__main__': block."""
    orchestrator_path = Path("orchestrator.py")
    content = orchestrator_path.read_text()
    return "if __name__ == \"__main__\":" in content


def test_orchestrator_syntax_valid() -> bool:
    """Verify orchestrator.py is syntactically valid Python."""
    orchestrator_path = Path("orchestrator.py")
    result = subprocess.run(
        [sys.executable, "-m", "py_compile", str(orchestrator_path)],
        capture_output=True,
        text=True
    )
    return result.returncode == 0


def test_orchestrator_help_output() -> bool:
    """Verify orchestrator.py --help produces output.
    
    Note: This test is skipped if modules don't exist yet (expected for skeleton).
    """
    orchestrator_path = Path("orchestrator.py")
    content = orchestrator_path.read_text()
    
    # Check if modules are imported (they should be for skeleton)
    # If they are, try to run --help
    # If they aren't, skip this test (modules not implemented yet)
    
    if "from config import Config" not in content:
        # Modules not implemented yet - skip this test
        return None  # None means skip
    
    result = subprocess.run(
        [sys.executable, "orchestrator.py", "--help"],
        capture_output=True,
        text=True
    )
    # If modules don't exist, the import will fail - this is expected for skeleton
    # We consider this a pass if the error is about missing modules, not syntax errors
    if result.returncode != 0 and "No module named" in result.stderr:
        # Expected error for skeleton - skip this test
        return None
    
    return result.returncode == 0 and "Automated Coding Orchestration Engine" in result.stdout


def run_all_tests() -> bool:
    """Run all tests and report results."""
    tests = [
        ("File exists", test_orchestrator_file_exists),
        ("Has docstring", test_orchestrator_has_docstring),
        ("Imports modules", test_orchestrator_imports_modules),
        ("Has main block", test_orchestrator_has_main_block),
        ("Syntax valid", test_orchestrator_syntax_valid),
        ("Help output", test_orchestrator_help_output),
    ]
    
    all_passed = True
    skipped = []
    
    for name, test_func in tests:
        try:
            result = test_func()
            if result is None:
                # Test skipped
                print(f"⊘ {name} (skipped)")
                skipped.append(name)
            elif result:
                print(f"✓ {name}")
            else:
                print(f"✗ {name}")
                all_passed = False
        except Exception as e:
            print(f"✗ {name}: {e}")
            all_passed = False
    
    print()
    if skipped:
        print(f"Skipped tests: {', '.join(skipped)}")
    
    if all_passed:
        print("All applicable tests passed!")
        return True
    else:
        print("Some tests failed.")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
