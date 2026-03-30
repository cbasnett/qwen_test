"""
Tests for Config module edge cases.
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


def test_config_missing_file():
    """Test that ConfigError is raised when config file is missing."""
    config = Config("nonexistent.yaml")
    with pytest.raises(ConfigError, match="not found"):
        config.load()


def test_config_invalid_yaml():
    """Test that ConfigError is raised for invalid YAML."""
    config_content = """ollama:
  url: http://localhost:11434
github:
  token: test
  invalid: [broken
"""
    config_path = create_test_config(config_content)
    try:
        config = Config(config_path)
        with pytest.raises(ConfigError, match="Invalid YAML"):
            config.load()
    finally:
        os.unlink(config_path)


def test_config_missing_required_field():
    """Test that ConfigError is raised when required field is missing."""
    config_content = """ollama:
  url: http://localhost:11434
"""
    config_path = create_test_config(config_content)
    try:
        config = Config(config_path)
        config.load()
        with pytest.raises(ConfigError, match="Missing required"):
            config.validate()
    finally:
        os.unlink(config_path)


def test_config_empty_dict():
    """Test that empty config returns False for validate()."""
    config_content = """ollama:
  url: http://localhost:11434
github:
  token: test
"""
    config_path = create_test_config(config_content)
    try:
        config = Config(config_path)
        config.load()
        # Remove required fields to simulate empty config
        del config._config["ollama"]
        del config._config["github"]
        assert config.validate() is False
    finally:
        os.unlink(config_path)


def test_config_get_nested_key():
    """Test that get() works with nested keys."""
    config_content = """ollama:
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
        assert config.get("ollama.url") == "http://localhost:11434"
        assert config.get("ollama.timeout") == 60
        assert config.get("github.token") == "test-token"
        assert config.get("github.nonexistent", "default") == "default"
    finally:
        os.unlink(config_path)


def test_config_to_dict_returns_copy():
    """Test that to_dict() returns a deep copy."""
    config_content = """ollama:
  url: http://localhost:11434
github:
  token: test-token
"""
    config_path = create_test_config(config_content)
    try:
        config = Config(config_path)
        config.load()
        original = config.to_dict()
        modified = original["github"]["token"] = "modified"
        # Original should be unchanged
        assert config.github["token"] == "test-token"
    finally:
        os.unlink(config_path)


def test_config_set_env_override_nested():
    """Test that set_env_override works with nested keys."""
    config_content = """ollama:
  url: http://localhost:11434
github:
  token: default-token
  base_url: https://api.github.com
"""
    config_path = create_test_config(config_content)
    try:
        os.environ["ROO_GITHUB_BASE_URL"] = "https://custom.github.com"
        try:
            config = Config(config_path)
            config.load()
            config.set_env_override("github.base_url", "https://custom.github.com")
            assert config.github["base_url"] == "https://custom.github.com"
        finally:
            del os.environ["ROO_GITHUB_BASE_URL"]
    finally:
        os.unlink(config_path)


def test_config_model_mapping():
    """Test that model_mapping property returns the models dict."""
    config_content = """ollama:
  url: http://localhost:11434
github:
  token: test
models:
  architect: qwen3.5:9b
  qa: qwen3.5:9b
"""
    config_path = create_test_config(config_content)
    try:
        config = Config(config_path)
        config.load()
        assert config.model_mapping == config.models
        assert config.model_mapping["architect"] == "qwen3.5:9b"
    finally:
        os.unlink(config_path)


def test_config_set_env_override_no_env():
    """Test that set_env_override uses provided value when no env var."""
    config_content = """ollama:
  url: http://localhost:11434
github:
  token: default-token
"""
    config_path = create_test_config(config_content)
    try:
        # Ensure env var is not set
        if "ROO_GITHUB_TOKEN" in os.environ:
            del os.environ["ROO_GITHUB_TOKEN"]
        config = Config(config_path)
        config.load()
        config.set_env_override("github.token", "custom-token")
        assert config.github["token"] == "custom-token"
    finally:
        os.unlink(config_path)
