#!/usr/bin/env python3
"""
Direct fix for directory persistence issue.
Creates the config system and updates CLI to use it.
"""

import os
import shutil
from datetime import datetime

def main():
    """Implement directory persistence fix."""
    
    print("🗂️ Implementing directory persistence...")
    
    # 1. Create the brydo_config.py file
    config_content = '''"""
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
'''

    # Write the config module
    config_path = "src/otm/brydo_config.py"
    with open(config_path, 'w') as f:
        f.write(config_content)
    print(f"✅ Created {config_path}")
    
    # 2. Update the CLI file to use persistent directories
    cli_path = "src/otm/cli.py"
    
    if os.path.exists(cli_path):
        # Backup CLI
        backup_path = f"{cli_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        shutil.copy2(cli_path, backup_path)
        print(f"✅ Created backup: {backup_path}")
        
        # Read current CLI
        with open(cli_path, 'r') as f:
            content = f.read()
        
        # Add brydo_config import
        if "from otm.brydo_config import get_brydo_config" not in content:
            import_line = "from otm.brydo_config import get_brydo_config"
            # Find a good place to add import (after existing otm imports)
            import_pos = content.find("from otm.logger import setup_logging")
            if import_pos != -1:
                line_end = content.find('\n', import_pos)
                content = content[:line_end] + '\n' + import_line + content[line_end:]
        
        # Add helper function
        helper_func = '''
def get_default_todo_path():
    """Get the default todo.txt path from configuration."""
    brydo_config = get_brydo_config()
    return brydo_config.get_todo_path()

'''
        
        # Insert helper function before first @cli.command()
        first_command = content.find("@cli.command()")
        if first_command != -1 and "def get_default_todo_path():" not in content:
            content = content[:first_command] + helper_func + content[first_command:]
        
        # Update init command to be interactive
        old_init_start = content.find("@cli.command()\n@click.option('--path'")
        old_init_end = content.find('\n\n@cli.command()', old_init_start)
        if old_init_end == -1:  # If it's the last command
            old_init_end = content.find('\n\ndef main():', old_init_start)
        
        if old_init_start != -1 and old_init_end != -1:
            new_init = '''@cli.command()
@click.option('--path', help='Path to create the todo file (optional)')
def init(path):
    """Initializes the Brydo environment by creating a todo.txt file."""
    brydo_config = get_brydo_config()
    
    if path:
        # Path provided via command line
        todo_path = os.path.expanduser(path)
        directory = os.path.dirname(todo_path) or os.path.dirname(os.path.abspath(todo_path))
        brydo_config.set_directory(directory)
    else:
        # Interactive mode - ask user where to put files
        current_dir = brydo_config.get_directory()
        click.echo(f"📁 Where would you like to store your Brydo files?")
        click.echo(f"   Current default: {current_dir}")
        click.echo(f"   Press Enter to use default, or type a new path:")
        
        user_input = input("📂 Directory: ").strip()
        
        if user_input:
            directory = os.path.expanduser(user_input)
            brydo_config.set_directory(directory)
        
        todo_path = brydo_config.get_todo_path()
        
        click.echo(f"✅ Brydo will use directory: {brydo_config.get_directory()}")
        click.echo(f"📄 Todo file: {todo_path}")

    if os.path.exists(todo_path):
        click.echo(f"File already exists at {todo_path}")
        return

    # Ensure directory exists
    os.makedirs(os.path.dirname(todo_path), exist_ok=True)

    default_content = f"""###---todo---###
###---todo end---###
###---ghosts---###
###---ghosts end---###
###---no---###
###---no end---###
###---constructors---###
###---constructors end---###
###---tags---###
###---tags end---###
###---alias---###
###---alias end---###
###---default values---###
validation_enabled: true
strict_mode: false
archive_path: {brydo_config.get_done_path()}
postpone: 7d
expose_virtual_tags: false
###---default values end---###
###---queries---###
###---queries end---###
###---colors---###
###---colors end---###
"""

    try:
        with open(todo_path, 'w', encoding='utf-8') as f:
            f.write(default_content)
        click.echo(f"✅ Created todo file at {todo_path}")
        click.echo(f"🎯 All future Brydo commands will use this directory by default")
    except IOError as e:
        click.echo(click.style(f"Error creating file: {e}", fg='red'), err=True)
        sys.exit(1)'''
            
            content = content[:old_init_start] + new_init + content[old_init_end:]
        
        # Update other commands to use config default instead of 'todo.txt'
        # Replace all instances of default='todo.txt' with default=None
        content = content.replace("default='todo.txt'", "default=None")
        
        # Add filepath defaulting logic to each command
        commands = ['process', 'list', 'add', 'done', 'query', 'validate', 'benchmark']
        
        for cmd in commands:
            func_pattern = f"def {cmd}("
            func_start = content.find(func_pattern)
            
            if func_start != -1:
                # Find the function body start
                func_def_end = content.find(":", func_start)
                func_body_start = content.find('\n', func_def_end) + 1
                
                # Find the docstring end or first actual code line
                lines = content[func_body_start:].split('\n')
                insert_line = 0
                
                # Skip docstring if present
                for i, line in enumerate(lines):
                    if line.strip().startswith('"""') and '"""' in line[3:]:
                        insert_line = i + 1
                        break
                    elif line.strip().startswith('"""'):
                        # Multi-line docstring
                        for j in range(i + 1, len(lines)):
                            if '"""' in lines[j]:
                                insert_line = j + 1
                                break
                        break
                    elif line.strip() and not line.strip().startswith('"""'):
                        insert_line = i
                        break
                
                # Insert the filepath defaulting logic
                default_logic = "    if filepath is None:\n        filepath = get_default_todo_path()\n    "
                
                lines.insert(insert_line, default_logic)
                updated_func_body = '\n'.join(lines)
                
                # Replace in content
                func_body_end = content.find('\n\n@cli.command()', func_body_start)
                if func_body_end == -1:
                    func_body_end = content.find('\n\ndef main():', func_body_start)
                if func_body_end == -1:
                    func_body_end = len(content)
                
                content = content[:func_body_start] + updated_func_body[:func_body_end-func_body_start] + content[func_body_end:]
        
        # Write updated CLI
        with open(cli_path, 'w') as f:
            f.write(content)
        
        print("✅ Updated CLI with directory persistence")
    
    print("\n🚀 Now reinstall and test:")
    print("1. pipx reinstall .")
    print("2. bd init  # Should ask where to put files")
    print("3. bd process  # Should work from any directory")
    
    return True

if __name__ == "__main__":
    main()
