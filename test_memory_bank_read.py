"""Tests for MemoryBank read operations."""

import json
import os
import pytest
from pathlib import Path

from memory_bank import MemoryBank, MemoryBankError, FileNotFoundError


class TestMemoryBankRead:
    """Test MemoryBank read functionality."""
    
    @pytest.fixture
    def temp_memory_bank(self, tmp_path):
        """Create a temporary memory bank directory."""
        mb = MemoryBank(str(tmp_path / "memory-bank"))
        return mb
    
    def test_read_existing_file(self, temp_memory_bank):
        """Test reading an existing file."""
        # Create a test file
        test_data = {"project": "roo-code-clean-pack", "version": "1.0.0"}
        temp_memory_bank.write("project", test_data)
        
        # Read the file
        result = temp_memory_bank.read("project")
        
        assert result == test_data
        assert result["project"] == "roo-code-clean-pack"
        assert result["version"] == "1.0.0"
    
    def test_read_nonexistent_file(self, temp_memory_bank):
        """Test reading a non-existent file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError) as exc_info:
            temp_memory_bank.read("nonexistent")
        
        assert "File not found" in str(exc_info.value)
        assert "nonexistent.json" in str(exc_info.value)
    
    def test_read_empty_file(self, temp_memory_bank):
        """Test reading an empty file."""
        # Create an empty file
        file_path = temp_memory_bank.directory / "empty.json"
        file_path.write_text("{}")
        
        # Read the file
        result = temp_memory_bank.read("empty")
        
        assert result == {}
    
    def test_read_file_with_special_chars(self, temp_memory_bank):
        """Test reading a file with special characters in content."""
        test_data = {
            "message": "Hello, World!",
            "unicode": "你好世界",
            "emoji": "🚀",
            "newlines": "line1\nline2\nline3"
        }
        temp_memory_bank.write("special", test_data)
        
        # Read the file
        result = temp_memory_bank.read("special")
        
        assert result == test_data
    
    def test_read_large_file(self, temp_memory_bank):
        """Test reading a file with large content."""
        # Create a large file
        large_data = {
            "items": [
                {"id": i, "name": f"item_{i}", "value": i * 100}
                for i in range(1000)
            ]
        }
        temp_memory_bank.write("large", large_data)
        
        # Read the file
        result = temp_memory_bank.read("large")
        
        assert len(result["items"]) == 1000
        assert result["items"][0]["id"] == 0
        assert result["items"][999]["id"] == 999
    
    def test_read_file_created_between_list_and_read(self, temp_memory_bank):
        """Test reading a file created between list and read."""
        # List files before creating
        files_before = temp_memory_bank.list_files()
        
        # Create a file
        test_data = {"test": "data"}
        temp_memory_bank.write("newfile", test_data)
        
        # Read the file
        result = temp_memory_bank.read("newfile")
        
        assert result == test_data
    
    def test_read_file_with_nested_structure(self, temp_memory_bank):
        """Test reading a file with nested structure."""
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
        
        # Read the file
        result = temp_memory_bank.read("nested")
        
        assert result["project"]["name"] == "roo-code-clean-pack"
        assert len(result["project"]["tasks"]) == 2
    
    def test_read_file_with_boolean_values(self, temp_memory_bank):
        """Test reading a file with boolean values."""
        test_data = {
            "enabled": True,
            "disabled": False,
            "flag": True
        }
        temp_memory_bank.write("booleans", test_data)
        
        # Read the file
        result = temp_memory_bank.read("booleans")
        
        assert result["enabled"] is True
        assert result["disabled"] is False
        assert result["flag"] is True
    
    def test_read_file_with_null_values(self, temp_memory_bank):
        """Test reading a file with null values."""
        test_data = {
            "name": "test",
            "value": None,
            "optional": None
        }
        temp_memory_bank.write("nulls", test_data)
        
        # Read the file
        result = temp_memory_bank.read("nulls")
        
        assert result["name"] == "test"
        assert result["value"] is None
        assert result["optional"] is None
    
    def test_read_file_with_mixed_types(self, temp_memory_bank):
        """Test reading a file with mixed types."""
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
        
        # Read the file
        result = temp_memory_bank.read("mixed")
        
        assert result["string"] == "text"
        assert result["integer"] == 42
        assert result["float"] == 3.14
        assert result["boolean"] is True
        assert result["null"] is None
        assert result["array"] == [1, 2, 3]
        assert result["object"]["nested"] == "value"
