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
        """Set a configuration value from environment variable or fallback to value."""
        env_key = f"ROO_{key.upper()}"
        env_value = os.environ.get(env_key)

        # Use env value if present, otherwise use the provided value
        if env_value is not None:
            # Parse boolean and numeric values from env
            if env_value.lower() in ("true", "yes", "1"):
                final_value = True
            elif env_value.lower() in ("false", "no", "0"):
                final_value = False
            else:
                try:
                    final_value = int(env_value)
                except ValueError:
                    try:
                        final_value = float(env_value)
                    except ValueError:
                        final_value = env_value  # Keep as string
        else:
            # No env var, use the provided value (parse it too)
            if value.lower() in ("true", "yes", "1"):
                final_value = True
            elif value.lower() in ("false", "no", "0"):
                final_value = False
            else:
                try:
                    final_value = int(value)
                except ValueError:
                    try:
                        final_value = float(value)
                    except ValueError:
                        final_value = value  # Keep as string

        # Update the config - use deep copy to avoid modifying original
        import copy
        self._config = copy.deepcopy(self._config)
        keys = key.split(".")
        current = self._config
        for k in keys[:-1]:
            current = current.get(k, {})
        current[keys[-1]] = final_value

    def validate(self) -> bool:
        """Validate configuration completeness."""
        # Handle missing file gracefully
        if not self._config:
            return False
        required_fields = ["ollama", "github"]
        for field in required_fields:
            if field not in self._config:
                return False
        return True

    def to_dict(self) -> Dict[str, Any]:
        """Return configuration as dictionary (deep copy)."""
        import copy
        return copy.deepcopy(self._config)
