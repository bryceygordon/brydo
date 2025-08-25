"""
Brydo configuration management for persistent directory settings.
"""

import os
import json
from pathlib import Path
from typing import Optional


class BrydoConfig:
    """Manages Brydo's global configuration."""
    
    CONFIG_FILE = Path.home() / ".brydo_config"
    
    DEFAULT_CONFIG = {
        "todo_directory": str(Path.home()),
        "todo_filename": "todo.txt", 
        "done_filename": "done.txt",
        "version": "1.0.0"
    }
    
    def __init__(self):
        self._config = self.load_config()
    
    def load_config(self) -> dict:
        """Load configuration from file or create default."""
        if self.CONFIG_FILE.exists():
            try:
                with open(self.CONFIG_FILE, 'r') as f:
                    config = json.load(f)
                # Ensure all default keys exist
                for key, value in self.DEFAULT_CONFIG.items():
                    if key not in config:
                        config[key] = value
                return config
            except (json.JSONDecodeError, FileNotFoundError):
                return self.DEFAULT_CONFIG.copy()
        else:
            return self.DEFAULT_CONFIG.copy()
    
    def save_config(self):
        """Save current configuration to file."""
        try:
            with open(self.CONFIG_FILE, 'w') as f:
                json.dump(self._config, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save config: {e}")
    
    def get_todo_path(self) -> str:
        """Get full path to todo.txt file."""
        directory = Path(self._config["todo_directory"]).expanduser()
        return str(directory / self._config["todo_filename"])
    
    def get_done_path(self) -> str:
        """Get full path to done.txt file."""
        directory = Path(self._config["todo_directory"]).expanduser()
        return str(directory / self._config["done_filename"])
    
    def get_directory(self) -> str:
        """Get the configured directory path."""
        return str(Path(self._config["todo_directory"]).expanduser())
    
    def set_directory(self, directory: str):
        """Set the todo directory and save config."""
        self._config["todo_directory"] = str(Path(directory).expanduser())
        self.save_config()


def get_brydo_config() -> BrydoConfig:
    """Get the global Brydo configuration instance."""
    return BrydoConfig()
