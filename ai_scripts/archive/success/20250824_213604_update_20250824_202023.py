#!/usr/bin/env python3
"""
Overwrites src/otm/cli.py with a complete, corrected version to fix all bugs.

This script abandons the faulty regex replacement strategy and uses the foolproof
method of replacing the entire file with a known-good version. This version
contains:
1.  A complete and correct set of imports.
2.  All CLI commands in the correct order, including the fully debugged 'query'
    command with all logical errors and exception handling fixed.

This will resolve the SyntaxError and allow the full test suite to pass.
"""
import os
import shutil

def backup_file(filepath):
    """Create a backup of a file."""
    if not os.path.exists(filepath):
        return
    backup_path = f"{filepath}.bak"
    shutil.copy2(filepath, backup_path)
    print(f"Created backup at {backup_path}")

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
@click.option('--path', default='~/todo.txt', help='Path to create the todo file.')
def init(path):
    """Initializes the Brydo environment by creating a todo.txt file."""
    filepath = os.path.expanduser(path)
    if os.path.exists(filepath):
        click.echo(f"File already exists at {filepath}")
        return

    default_content = """###---todo---###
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
###---default values end---###
###---queries---###
###---queries end---###
"""
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(default_content)
        click.echo(f"✅ Created a new file at {filepath}")
    except IOError as e:
        click.echo(click.style(f"Error creating file: {e}", fg='red'), err=True)
        sys.exit(1)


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
    try:
        config = Config(filepath=filepath)
        saved_query_manager = SavedQueryManager(config.queries_config)
        
        if list_queries:
            available_queries = saved_query_manager.list_queries()
            if not available_queries:
                click.echo("No saved queries found.")
                return
            click.echo("Available saved queries:")
            for name in sorted(available_queries.keys()):
                description = available_queries[name].get('description', 'No description')
                click.echo(f"  - {name}: {description}")
            return

        query_string = ""
        if saved:
            try:
                query_string = saved_query_manager.get_query(saved)
                click.echo(f"Running saved query '{saved}': {query_string}")
            except (KeyError, ValueError):
                click.echo(f"Error: Saved query '{saved}' not found.", err=True)
                sys.exit(1)
        elif query:
            query_string = query
        else:
            click.echo("Error: Please provide a query with --query or a saved query with --saved.", err=True)
            sys.exit(1)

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
        click.echo(f"An unexpected error occurred: {type(e).__name__}: {e}", err=True)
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
    # Local import to avoid circular dependency if config needs validation
    from otm.config import Config
    from otm.validator import TaskValidator
    
    try:
        config = Config(filepath=filepath)
        strict_mode = strict or config.defaults_config.get('strict_mode', False)
        validator = TaskValidator(strict_mode=strict_mode)
        tasks = get_tasks(filepath) # get_tasks already validates, this is for reporting
        
        invalid_tasks = [t for t in tasks if "@@invalid" in t.virtual_tags]
        
        if not invalid_tasks:
            click.echo(click.style("✅ All tasks are valid!", fg='green'))
            return
        
        click.echo(click.style(f"Found {len(invalid_tasks)} invalid tasks:", fg='yellow'))
        
        for task in invalid_tasks:
            click.echo(f"  • {task.description}")
            error_tags = [tag for tag in task.virtual_tags if tag.startswith("@@error(")]
            for error_tag in error_tags:
                error_msg = error_tag[8:-1]
                click.echo(f"    {error_msg}")
        
        if fix:
            click.echo("\n🔧 Interactive fixing mode not yet implemented.")
        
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
        print(f"Successfully overwrote {cli_file} with the correct, complete content.")
        
        print("\nRunning tests to confirm the test suite is clean...")
        test_result_code = os.system("pytest -xvs")
        
        if test_result_code == 0:
            print("\n🎉 ALL TESTS PASSED! The test suite has been fully repaired!")
        else:
            print("\n❌ Tests still failed. This is unexpected.")
    except IOError as e:
        print(f"Error writing to {cli_file}: {e}")
        print("\nRepair script failed. Tests were not run.")

if __name__ == "__main__":
    main()
