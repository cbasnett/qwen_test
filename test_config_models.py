"""
Tests for Config module model mapping functionality.
"""

import os
import pytest
import tempfile

from config import Config, ConfigError


def create_test_config(content: str) -> str:
    """Create a temporary config file with given content."""
    fd, path = tempfile.mkstemp(suffix=".yaml")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(content)
        return path
    except Exception:
        os.close(fd)
        raise


def test_config_model_mapping():
    """Test that model mapping is loaded correctly."""
    config_content = """
ollama:
  url: http://localhost:11434
github:
  token: test-token
models:
  architect: qwen3.5:9b
  qa: qwen3.5:9b
  implementer: qwen3-coder:latest
"""
    config_path = create_test_config(config_content)
    try:
        config = Config(config_path)
        config.load()
        assert config.models["architect"] == "qwen3.5:9b"
        assert config.models["qa"] == "qwen3.5:9b"
        assert config.models["implementer"] == "qwen3-coder:latest"
    finally:
        os.unlink(config_path)


def test_config_model_mapping_property():
    """Test that model_mapping property returns the same dict."""
    config_content = """
ollama:
  url: http://localhost:11434
github:
  token: test-token
models:
  architect: qwen3.5:9b
"""
    config_path = create_test_config(config_content)
    try:
        config = Config(config_path)
        config.load()
        assert config.model_mapping is config.models
        assert config.model_mapping["architect"] == "qwen3.5:9b"
    finally:
        os.unlink(config_path)


def test_config_model_mapping_empty():
    """Test that model_mapping returns empty dict when not defined."""
    config_content = """
ollama:
  url: http://localhost:11434
github:
  token: test-token
"""
    config_path = create_test_config(config_content)
    try:
        config = Config(config_path)
        config.load()
        assert config.models == {}
        assert config.model_mapping == {}
    finally:
        os.unlink(config_path)


def test_config_model_mapping_missing_field():
    """Test that config loads without models field."""
    config_content = """
ollama:
  url: http://localhost:11434
github:
  token: test-token
"""
    config_path = create_test_config(config_content)
    try:
        config = Config(config_path)
        config.load()
        # Should not raise, just return empty mapping
        assert config.models == {}
    finally:
        os.unlink(config_path)


def test_config_model_mapping_update():
    """Test that model mapping can be updated after load."""
    config_content = """
ollama:
  url: http://localhost:11434
github:
  token: test-token
models:
  architect: qwen3.5:9b
"""
    config_path = create_test_config(config_content)
    try:
        config = Config(config_path)
        config.load()
        # Update the mapping
        config.models["new-model"] = "qwen3.5:9b"
        assert config.models["new-model"] == "qwen3.5:9b"
        assert config.model_mapping["new-model"] == "qwen3.5:9b"
    finally:
        os.unlink(config_path)
