"""
Config module for loading and managing configuration from config.yaml.
"""

import os
import yaml
from typing import Any, Dict, Optional


class ConfigError(Exception):
    """Exception raised for configuration errors."""
    pass


class Config:
    """Configuration class for loading and managing project settings."""

    def __init__(self, config_path: str = "config.yaml"):
        """Initialize Config with optional config path."""
        self.config_path = config_path
        self._config: Dict[str, Any] = {}
        self._model_mapping: Dict[str, str] = {}

    def load(self) -> None:
        """Load configuration from YAML file with validation."""
        if not os.path.exists(self.config_path):
            raise ConfigError(f"Configuration file not found: {self.config_path}")

        try:
            with open(self.config_path, "r") as f:
                self._config = yaml.safe_load(f) or {}
        except yaml.YAMLError as e:
            raise ConfigError(f"Invalid YAML syntax in {self.config_path}: {e}")

        # Validate required fields
        required_fields = ["ollama", "github"]
        for field in required_fields:
            if field not in self._config:
                raise ConfigError(f"Missing required configuration field: {field}")

        # Load model mapping if present
        if "models" in self._config:
            self._model_mapping = self._config["models"]

    @property
    def ollama(self) -> Dict[str, Any]:
        """Get Ollama configuration."""
        return self._config.get("ollama", {})

    @property
    def github(self) -> Dict[str, Any]:
        """Get GitHub configuration."""
        return self._config.get("github", {})

    @property
    def models(self) -> Dict[str, str]:
        """Get model mapping configuration."""
        return self._model_mapping

    @property
    def model_mapping(self) -> Dict[str, str]:
        """Get model mapping property (alias for models)."""
        return self._model_mapping

    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value by key path."""
        keys = key.split(".")
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def set_env_override(self, key: str, value: str) -> None:
        """Set a configuration value from environment variable."""
        env_key = f"ROO_{key.upper()}"
        env_value = os.environ.get(env_key)
        if env_value is not None:
            # Parse boolean and numeric values
            if env_value.lower() in ("true", "yes", "1"):
                value = True
            elif env_value.lower() in ("false", "no", "0"):
                value = False
            else:
                try:
                    value = int(env_value)
                except ValueError:
                    try:
                        value = float(env_value)
                    except ValueError:
                        pass  # Keep as string
            # Update the config
            keys = key.split(".")
            current = self._config
            for k in keys[:-1]:
                current = current.get(k, {})
            current[keys[-1]] = value

    def validate(self) -> bool:
        """Validate configuration completeness."""
        required_fields = ["ollama", "github"]
        for field in required_fields:
            if field not in self._config:
                return False
        return True

    def to_dict(self) -> Dict[str, Any]:
        """Return configuration as dictionary."""
        return self._config.copy()
