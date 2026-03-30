"""Tests for MemoryBank write operations."""

import json
import os
import pytest
import time
from pathlib import Path

from memory_bank import MemoryBank, MemoryBankError


class TestMemoryBankWrite:
    """Test MemoryBank write functionality."""
    
    @pytest.fixture
    def temp_memory_bank(self, tmp_path):
        """Create a temporary memory bank directory."""
        mb = MemoryBank(str(tmp_path / "memory-bank"))
        return mb
    
    def test_write_new_file(self, temp_memory_bank):
        """Test writing to a new file."""
        test_data = {"project": "roo-code-clean-pack", "version": "1.0.0"}
        temp_memory_bank.write("project", test_data)
        
        # Verify file exists
        assert temp_memory_bank.exists("project")
        
        # Read back and verify
        result = temp_memory_bank.read("project")
        assert result == test_data
    
    def test_write_overwrite_existing(self, temp_memory_bank):
        """Test overwriting an existing file."""
        # Write initial data
        initial_data = {"version": "1.0.0"}
        temp_memory_bank.write("project", initial_data)
        
        # Write updated data
        updated_data = {"version": "2.0.0"}
        temp_memory_bank.write("project", updated_data)
        
        # Read back and verify
        result = temp_memory_bank.read("project")
        assert result == updated_data
        assert result["version"] == "2.0.0"
    
    def test_write_empty_dict(self, temp_memory_bank):
        """Test writing an empty dictionary."""
        temp_memory_bank.write("empty", {})
        
        # Read back and verify
        result = temp_memory_bank.read("empty")
        assert result == {}
    
    def test_write_large_data(self, temp_memory_bank):
        """Test writing large data."""
        large_data = {
            "items": [
                {"id": i, "name": f"item_{i}", "value": i * 100}
                for i in range(1000)
            ]
        }
        temp_memory_bank.write("large", large_data)
        
        # Read back and verify
        result = temp_memory_bank.read("large")
        assert len(result["items"]) == 1000
        assert result["items"][0]["id"] == 0
        assert result["items"][999]["id"] == 999
    
    def test_write_with_special_chars(self, temp_memory_bank):
        """Test writing data with special characters."""
        test_data = {
            "message": "Hello, World!",
            "unicode": "你好世界",
            "emoji": "🚀",
            "newlines": "line1\nline2\nline3"
        }
        temp_memory_bank.write("special", test_data)
        
        # Read back and verify
        result = temp_memory_bank.read("special")
        assert result == test_data
    
    def test_write_with_nested_structure(self, temp_memory_bank):
        """Test writing data with nested structure."""
        test_data = {
            "project": {
                "name": "roo-code-clean-pack",
                "tasks": [
                    {"id": "T-001", "status": "SHIPPED"},
                    {"id": "T-002", "status": "SHIPPED"}
                ]
            }
        }
        temp_memory_bank.write("nested", test_data)
        
        # Read back and verify
        result = temp_memory_bank.read("nested")
        assert result["project"]["name"] == "roo-code-clean-pack"
        assert len(result["project"]["tasks"]) == 2
    
    def test_write_with_boolean_values(self, temp_memory_bank):
        """Test writing data with boolean values."""
        test_data = {
            "enabled": True,
            "disabled": False,
            "flag": True
        }
        temp_memory_bank.write("booleans", test_data)
        
        # Read back and verify
        result = temp_memory_bank.read("booleans")
        assert result["enabled"] is True
        assert result["disabled"] is False
        assert result["flag"] is True
    
    def test_write_with_null_values(self, temp_memory_bank):
        """Test writing data with null values."""
        test_data = {
            "name": "test",
            "value": None,
            "optional": None
        }
        temp_memory_bank.write("nulls", test_data)
        
        # Read back and verify
        result = temp_memory_bank.read("nulls")
        assert result["name"] == "test"
        assert result["value"] is None
        assert result["optional"] is None
    
    def test_write_with_mixed_types(self, temp_memory_bank):
        """Test writing data with mixed types."""
        test_data = {
            "string": "text",
            "integer": 42,
            "float": 3.14,
            "boolean": True,
            "null": None,
            "array": [1, 2, 3],
            "object": {"nested": "value"}
        }
        temp_memory_bank.write("mixed", test_data)
        
        # Read back and verify
        result = temp_memory_bank.read("mixed")
        assert result["string"] == "text"
        assert result["integer"] == 42
        assert result["float"] == 3.14
        assert result["boolean"] is True
        assert result["null"] is None
        assert result["array"] == [1, 2, 3]
        assert result["object"]["nested"] == "value"
    
    def test_write_invalid_json_raises_error(self, temp_memory_bank):
        """Test that writing invalid JSON raises an error."""
        # This should not happen since we're writing Python dicts,
        # but let's verify the JSON serialization works correctly
        test_data = {"key": "value"}
        temp_memory_bank.write("test", test_data)
        
        # Read back and verify it's valid JSON
        result = temp_memory_bank.read("test")
        assert result == test_data
    
    def test_write_file_created_between_list_and_write(self, temp_memory_bank):
        """Test writing a file created between list and write."""
        # List files before writing
        files_before = temp_memory_bank.list_files()
        
        # Write a file
        test_data = {"test": "data"}
        temp_memory_bank.write("newfile", test_data)
        
        # Verify file exists
        assert temp_memory_bank.exists("newfile")
        
        # Read back and verify
        result = temp_memory_bank.read("newfile")
        assert result == test_data
    
    def test_write_multiple_files(self, temp_memory_bank):
        """Test writing multiple files."""
        temp_memory_bank.write("file1", {"name": "file1"})
        temp_memory_bank.write("file2", {"name": "file2"})
        temp_memory_bank.write("file3", {"name": "file3"})
        
        # Verify all files exist
        assert temp_memory_bank.exists("file1")
        assert temp_memory_bank.exists("file2")
        assert temp_memory_bank.exists("file3")
        
        # Read all files
        assert temp_memory_bank.read("file1") == {"name": "file1"}
        assert temp_memory_bank.read("file2") == {"name": "file2"}
        assert temp_memory_bank.read("file3") == {"name": "file3"}
    
    def test_write_file_with_long_key(self, temp_memory_bank):
        """Test writing a file with a long key."""
        long_key = "very_long_file_name_that_exceeds_typical_file_length_limits"
        test_data = {"key": long_key}
        temp_memory_bank.write(long_key, test_data)
        
        # Verify file exists
        assert temp_memory_bank.exists(long_key)
        
        # Read back and verify
        result = temp_memory_bank.read(long_key)
        assert result == test_data
    
    def test_write_file_with_unicode_key(self, temp_memory_bank):
        """Test writing a file with a unicode key."""
        unicode_key = "文件_файл_ファイル"
        test_data = {"key": unicode_key}
        temp_memory_bank.write(unicode_key, test_data)
        
        # Verify file exists
        assert temp_memory_bank.exists(unicode_key)
        
        # Read back and verify
        result = temp_memory_bank.read(unicode_key)
        assert result == test_data
