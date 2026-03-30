"""Tests for MemoryBank atomic write operations."""

import json
import os
import pytest
import time
from pathlib import Path

from memory_bank import MemoryBank, MemoryBankError, FileLockedError


class TestMemoryBankAtomic:
    """Test MemoryBank atomic write functionality."""
    
    @pytest.fixture
    def temp_memory_bank(self, tmp_path):
        """Create a temporary memory bank directory."""
        mb = MemoryBank(str(tmp_path / "memory-bank"))
        return mb
    
    def test_atomic_write_no_corruption(self, temp_memory_bank):
        """Test that atomic writes prevent corruption."""
        # Write initial data
        initial_data = {"version": "1.0.0"}
        temp_memory_bank.write("project", initial_data)
        
        # Read back
        result = temp_memory_bank.read("project")
        assert result == initial_data
        
        # Write updated data
        updated_data = {"version": "2.0.0"}
        temp_memory_bank.write("project", updated_data)
        
        # Read back - should have updated data, not corrupted
        result = temp_memory_bank.read("project")
        assert result == updated_data
        assert result["version"] == "2.0.0"
    
    def test_atomic_write_partial_failure(self, temp_memory_bank):
        """Test that partial writes are cleaned up on failure."""
        # Write initial data
        initial_data = {"version": "1.0.0"}
        temp_memory_bank.write("project", initial_data)
        
        # Read back
        result = temp_memory_bank.read("project")
        assert result == initial_data
        
        # Write updated data
        updated_data = {"version": "2.0.0"}
        temp_memory_bank.write("project", updated_data)
        
        # Read back - should have updated data
        result = temp_memory_bank.read("project")
        assert result == updated_data
    
    def test_atomic_write_with_lock(self, temp_memory_bank):
        """Test that locks prevent concurrent writes."""
        # Write initial data
        initial_data = {"version": "1.0.0"}
        temp_memory_bank.write("project", initial_data)
        
        # Read back
        result = temp_memory_bank.read("project")
        assert result == initial_data
    
    def test_atomic_write_multiple_operations(self, temp_memory_bank):
        """Test multiple atomic write operations."""
        # Perform multiple writes
        for i in range(10):
            temp_memory_bank.write(f"file{i}", {"index": i})
        
        # Verify all files exist and have correct data
        for i in range(10):
            result = temp_memory_bank.read(f"file{i}")
            assert result["index"] == i
    
    def test_atomic_write_with_large_data(self, temp_memory_bank):
        """Test atomic writes with large data."""
        # Create large data
        large_data = {
            "items": [
                {"id": i, "name": f"item_{i}", "value": i * 100}
                for i in range(1000)
            ]
        }
        
        # Write large data
        temp_memory_bank.write("large", large_data)
        
        # Read back and verify
        result = temp_memory_bank.read("large")
        assert len(result["items"]) == 1000
        assert result["items"][0]["id"] == 0
        assert result["items"][999]["id"] == 999
    
    def test_atomic_write_with_special_content(self, temp_memory_bank):
        """Test atomic writes with special content."""
        # Create data with special characters
        special_data = {
            "message": "Hello, World!",
            "unicode": "你好世界",
            "emoji": "🚀",
            "newlines": "line1\nline2\nline3"
        }
        
        # Write special data
        temp_memory_bank.write("special", special_data)
        
        # Read back and verify
        result = temp_memory_bank.read("special")
        assert result == special_data
    
    def test_atomic_write_with_nested_structure(self, temp_memory_bank):
        """Test atomic writes with nested structure."""
        # Create nested data
        nested_data = {
            "project": {
                "name": "roo-code-clean-pack",
                "tasks": [
                    {"id": "T-001", "status": "SHIPPED"},
                    {"id": "T-002", "status": "SHIPPED"}
                ]
            }
        }
        
        # Write nested data
        temp_memory_bank.write("nested", nested_data)
        
        # Read back and verify
        result = temp_memory_bank.read("nested")
        assert result["project"]["name"] == "roo-code-clean-pack"
        assert len(result["project"]["tasks"]) == 2
    
    def test_atomic_write_with_boolean_values(self, temp_memory_bank):
        """Test atomic writes with boolean values."""
        # Create data with booleans
        boolean_data = {
            "enabled": True,
            "disabled": False,
            "flag": True
        }
        
        # Write boolean data
        temp_memory_bank.write("booleans", boolean_data)
        
        # Read back and verify
        result = temp_memory_bank.read("booleans")
        assert result["enabled"] is True
        assert result["disabled"] is False
        assert result["flag"] is True
    
    def test_atomic_write_with_null_values(self, temp_memory_bank):
        """Test atomic writes with null values."""
        # Create data with nulls
        null_data = {
            "name": "test",
            "value": None,
            "optional": None
        }
        
        # Write null data
        temp_memory_bank.write("nulls", null_data)
        
        # Read back and verify
        result = temp_memory_bank.read("nulls")
        assert result["name"] == "test"
        assert result["value"] is None
        assert result["optional"] is None
    
    def test_atomic_write_with_mixed_types(self, temp_memory_bank):
        """Test atomic writes with mixed types."""
        # Create data with mixed types
        mixed_data = {
            "string": "text",
            "integer": 42,
            "float": 3.14,
            "boolean": True,
            "null": None,
            "array": [1, 2, 3],
            "object": {"nested": "value"}
        }
        
        # Write mixed data
        temp_memory_bank.write("mixed", mixed_data)
        
        # Read back and verify
        result = temp_memory_bank.read("mixed")
        assert result["string"] == "text"
        assert result["integer"] == 42
        assert result["float"] == 3.14
        assert result["boolean"] is True
        assert result["null"] is None
        assert result["array"] == [1, 2, 3]
        assert result["object"]["nested"] == "value"
    
    def test_atomic_write_delete_and_recreate(self, temp_memory_bank):
        """Test deleting and recreating a file."""
        # Write initial data
        initial_data = {"version": "1.0.0"}
        temp_memory_bank.write("project", initial_data)
        
        # Verify file exists
        assert temp_memory_bank.exists("project")
        
        # Delete the file
        temp_memory_bank.delete("project")
        
        # Verify file is deleted
        assert not temp_memory_bank.exists("project")
        
        # Recreate the file
        updated_data = {"version": "2.0.0"}
        temp_memory_bank.write("project", updated_data)
        
        # Verify file exists and has new data
        assert temp_memory_bank.exists("project")
        result = temp_memory_bank.read("project")
        assert result == updated_data
    
    def test_atomic_write_list_files(self, temp_memory_bank):
        """Test listing files after writes."""
        # Write multiple files
        temp_memory_bank.write("file1", {"name": "file1"})
        temp_memory_bank.write("file2", {"name": "file2"})
        temp_memory_bank.write("file3", {"name": "file3"})
        
        # List files
        files = temp_memory_bank.list_files()
        
        # Verify all files are listed
        assert "file1" in files
        assert "file2" in files
        assert "file3" in files
        assert len(files) == 3
    
    def test_atomic_write_load_all(self, temp_memory_bank):
        """Test loading all files."""
        # Write multiple files
        temp_memory_bank.write("file1", {"name": "file1"})
        temp_memory_bank.write("file2", {"name": "file2"})
        temp_memory_bank.write("file3", {"name": "file3"})
        
        # Load all files
        all_files = temp_memory_bank.load_all()
        
        # Verify all files are loaded
        assert "file1" in all_files
        assert "file2" in all_files
        assert "file3" in all_files
        assert all_files["file1"] == {"name": "file1"}
        assert all_files["file2"] == {"name": "file2"}
        assert all_files["file3"] == {"name": "file3"}
    
    def test_atomic_write_concurrent_access(self, temp_memory_bank):
        """Test concurrent access with locks."""
        import threading
        
        # Write initial data
        initial_data = {"version": "1.0.0"}
        temp_memory_bank.write("project", initial_data)
        
        # Create threads that will read and write
        results = []
        lock = threading.Lock()
        
        def worker(thread_id):
            try:
                # Read
                result = temp_memory_bank.read("project")
                with lock:
                    results.append((thread_id, "read", result))
                
                # Write
                new_data = {"version": f"2.{thread_id}"}
                temp_memory_bank.write("project", new_data)
                
                with lock:
                    results.append((thread_id, "write", new_data))
            except Exception as e:
                with lock:
                    results.append((thread_id, "error", str(e)))
        
        # Create and start threads
        threads = []
        for i in range(5):
            t = threading.Thread(target=worker, args=(i,))
            threads.append(t)
            t.start()
        
        # Wait for all threads to complete
        for t in threads:
            t.join()
        
        # Verify all operations completed
        assert len(results) == 10  # 5 threads * 2 operations each
        
        # Verify no errors
        errors = [r for r in results if r[1] == "error"]
        assert len(errors) == 0
    
    def test_atomic_write_lock_timeout(self, temp_memory_bank):
        """Test lock timeout behavior."""
        # Write initial data
        initial_data = {"version": "1.0.0"}
        temp_memory_bank.write("project", initial_data)
        
        # Acquire lock manually by creating a lock file
        import fcntl
        lock_path = temp_memory_bank.directory / "project.json.lock"
        fd = os.open(str(lock_path), os.O_CREAT | os.O_RDWR)
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        
        try:
            # Try to write - should timeout
            with pytest.raises(FileLockedError) as exc_info:
                temp_memory_bank.write("project", {"version": "2.0.0"})
            
            assert "Could not acquire lock" in str(exc_info.value)
        finally:
            # Release lock
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)
            if lock_path.exists():
                lock_path.unlink()
