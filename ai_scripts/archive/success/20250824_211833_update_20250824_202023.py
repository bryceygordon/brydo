#!/usr/bin/env python3
"""
Fixes test suite regressions by restoring the query command and dependencies in src/otm/cli.py.

This script addresses two issues:
1.  Adds 'import os' and other necessary imports to src/otm/cli.py, resolving mocking
    AttributeErrors in tests/test_cli.py.
2.  Re-implements the full 'query' command in src/otm/cli.py, which was lost during a
    recent refactor. This will fix the 5 failing tests in tests/test_query_engine.py.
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

def restore_cli_functionality(cli_path="src/otm/cli.py"):
    """
    Adds missing imports and the query command to the CLI file.
    """
    print(f"Attempting to patch {cli_path}...")
    backup_file(cli_path)

    try:
        with open(cli_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {cli_path} not found.")
        return False

    # 1. Add missing imports
    required_imports = """
import os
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
"""
    
    # Replace the existing imports block
    content = re.sub(
        r'import click.*?from otm\.task import Task', 
        required_imports.strip(), 
        content, 
        flags=re.DOTALL
    )

    # 2. Define the query command to be inserted
    query_command_code = """
@cli.command()
@click.option('--query', '-q', help='SQL-like query string to execute')
@click.option('--saved', '-s', help='Name of saved query to execute')
@click.option('--list', 'list_queries', is_flag=True, help='List available saved queries')
@click.argument('filepath', default='todo.txt', type=click.Path(exists=True))
def query(query, saved, list_queries, filepath):
    \"\"\"Execute advanced queries against tasks.\"\"\"
    config = Config(filepath=filepath)
    saved_query_manager = SavedQueryManager(config.queries_config)
    
    if list_queries:
        available = saved_query_manager.list_queries()
        if not available:
            click.echo("No saved queries found.")
            return
        click.echo("Available saved queries:")
        for name, details in available.items():
            click.echo(f"  - {name}: {details.get('description', 'No description')}")
        return

    query_string = ""
    if saved:
        try:
            query_string = saved_query_manager.get_query(saved)
            click.echo(f"Running saved query '{saved}': {query_string}")
        except ValueError as e:
            click.echo(f"Error: {e}", err=True)
            sys.exit(1)
    elif query:
        query_string = query
    else:
        click.echo("Error: Please provide a query with --query or a saved query with --saved.", err=True)
        sys.exit(1)

    try:
        tasks = get_tasks(todo_filepath=filepath)
        parser = QueryParser()
        executor = QueryExecutor()
        
        ast = parser.parse(query_string)
        results = executor.execute(ast, tasks)
        
        if not results:
            click.echo("No tasks matched the query.")
            return
            
        display = ColorizedDisplay()
        display.display_tasks(results)

    except Exception as e:
        click.echo(f"An error occurred during query execution: {e}", err=True)
        sys.exit(1)
"""

    # 3. Insert the query command before the 'list' command
    insertion_point_pattern = re.compile(r'^@cli\.command\(\)\s+def list\(', re.MULTILINE)
    if insertion_point_pattern.search(content):
        content = insertion_point_pattern.sub(query_command_code.strip() + "\n\n" + r'@cli.command()' + "\ndef list(", content, count=1)
        print("Successfully inserted query command.")
    else:
        print("Warning: Could not find the 'list' command. Appending query command to the end.")
        content += "\n" + query_command_code

    try:
        with open(cli_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Successfully patched {cli_path}")
        return True
    except IOError as e:
        print(f"Error writing to {cli_path}: {e}")
        return False

def main():
    cli_file = "src/otm/cli.py"
    
    # We need to find the actual CLI file first
    if not os.path.exists(cli_file):
        print(f"Could not find {cli_file}. Searching for it.")
        found = False
        for root, _, files in os.walk('src'):
            if 'cli.py' in files:
                cli_file = os.path.join(root, 'cli.py')
                print(f"Found CLI file at: {cli_file}")
                found = True
                break
        if not found:
            print("Fatal: Could not find cli.py in the src directory.")
            return

    success = restore_cli_functionality(cli_file)

    if success:
        print("\nRunning tests to verify the fix...")
        test_result_code = os.system("pytest -xvs")
        
        if test_result_code == 0:
            print("\n✅ All tests passed! The test suite has been successfully repaired.")
        else:
            print("\n❌ Tests failed. Please review the output above.")
    else:
        print("\nPatching failed. Tests were not run.")

if __name__ == "__main__":
    main()
