"""
Tests for Config module YAML loading functionality.
"""

import os
import pytest
import tempfile
import yaml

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


def test_config_load_valid_yaml():
    """Test loading a valid YAML configuration."""
    config_content = """
ollama:
  url: http://localhost:11434
  timeout: 60
github:
  token: test-token
  base_url: https://api.github.com
"""
    config_path = create_test_config(config_content)
    try:
        config = Config(config_path)
        config.load()
        assert config.ollama["url"] == "http://localhost:11434"
        assert config.github["token"] == "test-token"
    finally:
        os.unlink(config_path)


def test_config_load_missing_file():
    """Test that loading a missing config file raises ConfigError."""
    config = Config("nonexistent.yaml")
    with pytest.raises(ConfigError, match="Configuration file not found"):
        config.load()


def test_config_load_invalid_yaml():
    """Test that loading invalid YAML raises ConfigError."""
    config_content = """
ollama:
  url: http://localhost:11434
  invalid: [unclosed
github:
  token: test
"""
    config_path = create_test_config(config_content)
    try:
        config = Config(config_path)
        with pytest.raises(ConfigError, match="Invalid YAML syntax"):
            config.load()
    finally:
        os.unlink(config_path)


def test_config_load_missing_required_field():
    """Test that loading config without required fields raises ConfigError."""
    config_content = """
models:
  architect: qwen3.5:9b
"""
    config_path = create_test_config(config_content)
    try:
        config = Config(config_path)
        with pytest.raises(ConfigError, match="Missing required configuration field"):
            config.load()
    finally:
        os.unlink(config_path)


def test_config_get_method():
    """Test the get() method for nested keys."""
    config_content = """
ollama:
  url: http://localhost:11434
  timeout: 60
github:
  token: test-token
"""
    config_path = create_test_config(config_content)
    try:
        config = Config(config_path)
        config.load()
        assert config.get("ollama.url") == "http://localhost:11434"
        assert config.get("ollama.timeout") == 60
        assert config.get("nonexistent", "default") == "default"
    finally:
        os.unlink(config_path)


def test_config_to_dict():
    """Test that to_dict() returns a copy of config."""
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
        config_dict = config.to_dict()
        assert config_dict["ollama"]["url"] == "http://localhost:11434"
        # Verify it's a copy
        config_dict["ollama"]["url"] = "modified"
        assert config.ollama["url"] == "http://localhost:11434"
    finally:
        os.unlink(config_path)


def test_config_validate_valid():
    """Test that validate() returns True for valid config."""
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
        assert config.validate() is True
    finally:
        os.unlink(config_path)


def test_config_validate_invalid():
    """Test that validate() returns False for invalid config."""
    config_content = """
models:
  architect: qwen3.5:9b
"""
    config_path = create_test_config(config_content)
    try:
        config = Config(config_path)
        config.load()
        assert config.validate() is False
    finally:
        os.unlink(config_path)
