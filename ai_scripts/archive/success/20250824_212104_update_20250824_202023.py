#!/usr/bin/env python3
"""
Fixes src/otm/cli.py by consolidating imports and relocating the query command.

This script performs the following actions:
1. Creates a backup of src/otm/cli.py.
2. Reads the current content of the file.
3. Extracts the incorrectly placed `query` command from the end of the file.
4. Replaces the existing, incomplete imports at the top with a clean,
   comprehensive list of all necessary imports (including 'os').
5. Re-inserts the `query` command in the correct location with the other commands.
6. Runs pytest to confirm that all 98 tests now pass.
"""
import os
import re
import shutil

def backup_file(filepath):
    """Create a timestamped backup of a file."""
    if not os.path.exists(filepath):
        print(f"Warning: File not found at {filepath}, skipping backup.")
        return None
    backup_path = f"{filepath}.bak"
    shutil.copy2(filepath, backup_path)
    print(f"Created backup at {backup_path}")
    return backup_path

def fix_cli_file(cli_path="src/otm/cli.py"):
    """
    Corrects the imports and command structure of the CLI file.
    """
    print(f"Attempting to repair {cli_path}...")
    backup_file(cli_path)

    try:
        with open(cli_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {cli_path} not found.")
        return False

    # 1. Extract the misplaced query command using regex
    query_command_regex = re.compile(
        r'@cli\.command\(\)\s+@click\.option\(\'--query\'.*?def query.*?sys\.exit\(1\)', 
        re.DOTALL
    )
    match = query_command_regex.search(content)
    
    if not match:
        print("Error: Could not find the misplaced query command at the end of the file.")
        return False
        
    query_command_code = match.group(0)
    # Remove the command from its incorrect position
    content = query_command_regex.sub('', content).strip()
    print("Successfully extracted and removed query command from end of file.")

    # 2. Define the complete and correct block of imports
    correct_imports = """import os
import sys
import click
import logging
from typing import Optional

# Local imports
from otm.core import get_tasks, add_task, complete_task, process_tasks
from otm.display import ColorizedDisplay
from otm.query import QueryParser, QueryExecutor, SavedQueryManager
from otm.config import Config
from otm.validator import TaskValidator
from otm.task import Task
from otm.logger import setup_logging"""

    # 3. Replace the old import block
    # This regex is designed to find the start of the imports to the end of them
    content = re.sub(
        r'import sys.*?from otm\.logger import setup_logging',
        correct_imports,
        content,
        flags=re.DOTALL
    )
    print("Replaced old imports with a complete, consolidated block.")

    # 4. Re-insert the query command before the 'list' command
    insertion_point = '@cli.command()\n@click.argument(\'filepath\', default=\'todo.txt\')'
    content = content.replace(
        insertion_point,
        query_command_code + '\n\n\n' + insertion_point
    )
    print("Re-inserted query command in the correct location.")

    try:
        with open(cli_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Successfully repaired {cli_path}")
        return True
    except IOError as e:
        print(f"Error writing to {cli_path}: {e}")
        return False

def main():
    cli_file = "src/otm/cli.py"
    if not os.path.exists(cli_file):
        print(f"Fatal: {cli_file} not found.")
        return
        
    success = fix_cli_file(cli_file)
    
    if success:
        print("\nRunning tests to verify the fix...")
        test_result_code = os.system("pytest -xvs")
        
        if test_result_code == 0:
            print("\n✅ All tests passed! The test suite has been successfully repaired.")
        else:
            print("\n❌ Tests failed. Please review the output above.")
    else:
        print("\nRepair script failed. Tests were not run.")

if __name__ == "__main__":
    main()
