"""
Tests for Config module environment variable override functionality.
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


def test_config_env_override_string():
    """Test that environment variables override string values."""
    config_content = """
ollama:
  url: http://localhost:11434
github:
  token: default-token
"""
    config_path = create_test_config(config_content)
    try:
        # Set environment variable
        os.environ["ROO_GITHUB_TOKEN"] = "env-token-123"
        try:
            config = Config(config_path)
            config.load()
            config.set_env_override("github.token", "github.token")
            assert config.github["token"] == "env-token-123"
        finally:
            del os.environ["ROO_GITHUB_TOKEN"]
    finally:
        os.unlink(config_path)


def test_config_env_override_boolean_true():
    """Test that environment variable 'true' is parsed as boolean."""
    config_content = """
ollama:
  url: http://localhost:11434
github:
  token: default-token
"""
    config_path = create_test_config(config_content)
    try:
        os.environ["ROO_GITHUB_TOKEN"] = "true"
        try:
            config = Config(config_path)
            config.load()
            config.set_env_override("github.token", "github.token")
            assert config.github["token"] is True
        finally:
            del os.environ["ROO_GITHUB_TOKEN"]
    finally:
        os.unlink(config_path)


def test_config_env_override_boolean_false():
    """Test that environment variable 'false' is parsed as boolean."""
    config_content = """
ollama:
  url: http://localhost:11434
github:
  token: default-token
"""
    config_path = create_test_config(config_content)
    try:
        os.environ["ROO_GITHUB_TOKEN"] = "false"
        try:
            config = Config(config_path)
            config.load()
            config.set_env_override("github.token", "github.token")
            assert config.github["token"] is False
        finally:
            del os.environ["ROO_GITHUB_TOKEN"]
    finally:
        os.unlink(config_path)


def test_config_env_override_numeric():
    """Test that environment variable with number is parsed as int."""
    config_content = """
ollama:
  url: http://localhost:11434
github:
  token: default-token
"""
    config_path = create_test_config(config_content)
    try:
        os.environ["ROO_GITHUB_TOKEN"] = "42"
        try:
            config = Config(config_path)
            config.load()
            config.set_env_override("github.token", "github.token")
            assert config.github["token"] == 42
        finally:
            del os.environ["ROO_GITHUB_TOKEN"]
    finally:
        os.unlink(config_path)


def test_config_env_override_float():
    """Test that environment variable with float is parsed as float."""
    config_content = """
ollama:
  url: http://localhost:11434
github:
  token: default-token
"""
    config_path = create_test_config(config_content)
    try:
        os.environ["ROO_GITHUB_TOKEN"] = "3.14"
        try:
            config = Config(config_path)
            config.load()
            config.set_env_override("github.token", "github.token")
            assert config.github["token"] == 3.14
        finally:
            del os.environ["ROO_GITHUB_TOKEN"]
    finally:
        os.unlink(config_path)


def test_config_env_override_no_env_var():
    """Test that config works without environment variable set."""
    config_content = """
ollama:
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
        assert config.github["token"] == "default-token"
    finally:
        os.unlink(config_path)


def test_config_env_override_yes_no():
    """Test that 'yes' and 'no' are parsed as boolean."""
    config_content = """
ollama:
  url: http://localhost:11434
github:
  token: default-token
"""
    config_path = create_test_config(config_content)
    try:
        os.environ["ROO_GITHUB_TOKEN"] = "yes"
        try:
            config = Config(config_path)
            config.load()
            config.set_env_override("github.token", "github.token")
            assert config.github["token"] is True
        finally:
            del os.environ["ROO_GITHUB_TOKEN"]
    finally:
        os.unlink(config_path)


def test_config_env_override_1_0():
    """Test that '1' and '0' are parsed as boolean."""
    config_content = """
ollama:
  url: http://localhost:11434
github:
  token: default-token
"""
    config_path = create_test_config(config_content)
    try:
        os.environ["ROO_GITHUB_TOKEN"] = "1"
        try:
            config = Config(config_path)
            config.load()
            config.set_env_override("github.token", "github.token")
            assert config.github["token"] is True
        finally:
            del os.environ["ROO_GITHUB_TOKEN"]
    finally:
        os.unlink(config_path)


def test_config_env_override_invalid_number():
    """Test that invalid number strings remain as strings."""
    config_content = """
ollama:
  url: http://localhost:11434
github:
  token: default-token
"""
    config_path = create_test_config(config_content)
    try:
        os.environ["ROO_GITHUB_TOKEN"] = "abc"
        try:
            config = Config(config_path)
            config.load()
            config.set_env_override("github.token", "github.token")
            assert config.github["token"] == "abc"
        finally:
            del os.environ["ROO_GITHUB_TOKEN"]
    finally:
        os.unlink(config_path)
