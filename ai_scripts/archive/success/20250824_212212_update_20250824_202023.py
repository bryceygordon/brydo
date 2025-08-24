#!/usr/bin/env python3
"""
Overwrites src/otm/cli.py with a complete, corrected version.

This script replaces the faulty cli.py with a new file containing:
1. A complete and correct set of imports at the top.
2. All CLI commands, including 'query', in the correct order and location.
This foolproof method avoids any regex or parsing errors by replacing the
entire file content.
"""
import os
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

# This string contains the entire, correct content for the cli.py file.
CORRECT_CLI_CONTENT = r'''import os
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
from otm.logger import setup_logging


@click.group()
def cli():
    """Brydo Task Manager - Command Line Interface."""
    setup_logging()


@cli.command()
@click.argument('filepath', default='todo.txt')
@click.option('--backup', '-b', is_flag=True, help='Create backup before processing')
@click.option('--archive-path', help='Path for completed task archive')
def process(filepath, backup, archive_path):
    """Process tasks from todo file."""
    try:
        process_tasks(filepath, backup=backup, archive_path=archive_path)
        click.echo("✅ Tasks processed successfully!")
    except Exception as e:
        click.echo(click.style(f"Error processing tasks: {e}", fg='red'))
        sys.exit(1)


@cli.command()
@click.option('--query', '-q', help='SQL-like query string to execute')
@click.option('--saved', '-s', help='Name of saved query to execute')
@click.option('--list', 'list_queries', is_flag=True, help='List available saved queries')
@click.argument('filepath', default='todo.txt', type=click.Path(exists=True))
def query(query, saved, list_queries, filepath):
    """Execute advanced queries against tasks."""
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


@cli.command()
@click.argument('filepath', default='todo.txt')
@click.option('--tag', help='Filter tasks by tag')
def list(filepath, tag):
    """List all tasks."""
    try:
        tasks = get_tasks(filepath, tag_filter=tag)
        if not tasks:
            click.echo("No tasks found.")
            return
        
        for task in tasks:
            status = "✓" if task.is_completed else " "
            click.echo(f"[{status}] {task.number}. {task.description}")
    except Exception as e:
        click.echo(click.style(f"Error listing tasks: {e}", fg='red'))
        sys.exit(1)


@cli.command()
@click.argument('description')
@click.argument('filepath', default='todo.txt')
def add(description, filepath):
    """Add a new task."""
    try:
        add_task(filepath, description)
        click.echo(f"✅ Added task: {description}")
    except Exception as e:
        click.echo(click.style(f"Error adding task: {e}", fg='red'))
        sys.exit(1)


@cli.command()
@click.argument('task_number', type=int)
@click.argument('filepath', default='todo.txt')
def done(task_number, filepath):
    """Mark a task as completed."""
    try:
        complete_task(filepath, task_number)
        click.echo(f"✅ Completed task {task_number}")
    except Exception as e:
        click.echo(click.style(f"Error completing task: {e}", fg='red'))
        sys.exit(1)


@cli.command()
@click.option('--fix', is_flag=True, help='Interactive mode to fix validation errors')
@click.option('--strict', is_flag=True, help='Use strict validation mode')
@click.argument('filepath', default='todo.txt')
def validate(fix, strict, filepath):
    """Validate tasks for errors and mark invalid ones."""
    from otm.config import Config
    from otm.validator import TaskValidator
    
    try:
        # Load configuration
        config = Config(filepath=filepath)
        
        # Override strict mode if specified
        strict_mode = strict or config.defaults_config.get('strict_mode', False)
        
        # Create validator
        validator = TaskValidator(strict_mode=strict_mode)
        
        # Get and validate tasks
        tasks = get_tasks(filepath)
        
        # Count invalid tasks
        invalid_tasks = [t for t in tasks if "@@invalid" in t.virtual_tags]
        
        if not invalid_tasks:
            click.echo(click.style("✅ All tasks are valid!", fg='green'))
            return
        
        # Report validation errors
        click.echo(click.style(f"Found {len(invalid_tasks)} invalid tasks:", fg='yellow'))
        
        for task in invalid_tasks:
            click.echo(f"  • {task.description}")
            error_tags = [tag for tag in task.virtual_tags if tag.startswith("@@error(")]
            for error_tag in error_tags:
                error_msg = error_tag[8:-1]  # Remove @@error( and )
                click.echo(f"    {error_msg}")
        
        if fix:
            click.echo("\n🔧 Interactive fixing mode not yet implemented")
            click.echo("   Tasks have been marked with @@invalid for manual review")
        
    except Exception as e:
        click.echo(click.style(f"Error validating tasks: {e}", fg='red'))
        sys.exit(1)


def main():
    """Main entry point."""
    cli()


if __name__ == '__main__':
    main()
'''

def main():
    cli_file = "src/otm/cli.py"
    if not os.path.exists(cli_file):
        print(f"Fatal: {cli_file} not found.")
        return

    backup_file(cli_file)
    
    try:
        with open(cli_file, 'w', encoding='utf-8') as f:
            f.write(CORRECT_CLI_CONTENT)
        print(f"Successfully overwrote {cli_file} with the correct content.")
        
        print("\nRunning tests to verify the fix...")
        test_result_code = os.system("pytest -xvs")
        
        if test_result_code == 0:
            print("\n✅ All tests passed! The test suite has been successfully repaired.")
        else:
            print("\n❌ Tests failed. Please review the output above.")
    except IOError as e:
        print(f"Error writing to {cli_file}: {e}")
        print("\nRepair script failed. Tests were not run.")

if __name__ == "__main__":
    main()
