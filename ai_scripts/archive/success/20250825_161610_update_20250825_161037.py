#!/usr/bin/env python3
"""
Performs a full replacement of `src/otm/cli.py` to fix multiple,
persistent syntax and indentation errors throughout the file.
"""
import os
import shutil
import subprocess

def overwrite_and_fix_cli_file():
    """
    Overwrites the content of src/otm/cli.py with a known-good version,
    resolving all syntax errors.
    """
    file_to_patch = "src/otm/cli.py"
    backup_path = f"{file_to_patch}.ai_backup_full_overwrite"

    print(f"--- Performing full overwrite of {file_to_patch} ---")

    # 1. Create a backup
    try:
        shutil.copy2(file_to_patch, backup_path)
        print(f"✅ Created backup: {backup_path}")
    except FileNotFoundError:
        print(f"❌ Error: {file_to_patch} not found. Aborting.")
        return

    # 2. Define the complete, corrected content for the file
    corrected_content = """import os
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
from otm.brydo_config import get_brydo_config

def get_default_todo_path():
    \"\"\"Get the default todo.txt path from configuration.\"\"\"
    brydo_config = get_brydo_config()
    return brydo_config.get_todo_path()

@click.group()
def cli():
    \"\"\"Brydo Task Manager - Command Line Interface.\"\"\"
    setup_logging()

@cli.command()
@click.option('--path', help='Path to create the todo file (optional)')
def init(path):
    \"\"\"Initializes the Brydo environment by creating a todo.txt file.\"\"\"
    brydo_config = get_brydo_config()
    
    if path:
        todo_path = os.path.expanduser(path)
        directory = os.path.dirname(todo_path) or os.getcwd()
        brydo_config.set_directory(directory)
        todo_path = brydo_config.get_todo_path()
    else:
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

    os.makedirs(os.path.dirname(todo_path) or os.getcwd(), exist_ok=True)
    default_content = f\"\"\"###---todo---###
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
\"\"\"
    try:
        with open(todo_path, 'w', encoding='utf-8') as f:
            f.write(default_content)
        click.echo(f"✅ Created todo file at {todo_path}")
        click.echo(f"🎯 All future Brydo commands will use this directory by default")
    except IOError as e:
        click.echo(click.style(f"Error creating file: {e}", fg='red'), err=True)
        sys.exit(1)

@cli.command()
@click.argument('filepath', default=None)
@click.option('--backup', '-b', is_flag=True, help='Create backup before processing')
@click.option('--archive-path', help='Path for completed task archive')
def process(filepath, backup, archive_path):
    \"\"\"Process tasks from todo file.\"\"\"
    if filepath is None:
        filepath = get_default_todo_path()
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
@click.argument('filepath', default=None, required=False)
def query(query, saved, list_queries, filepath):
    \"\"\"Execute advanced queries against tasks.\"\"\"
    if filepath is None:
        filepath = get_default_todo_path()
    try:
        if not os.path.exists(filepath):
            click.echo(f"Error: Todo file not found at '{filepath}'. Run 'bd init' first.", err=True)
            sys.exit(1)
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
            except KeyError:
                click.echo(f"Error: Saved query '{saved}' not found.", err=True)
                sys.exit(1)
        elif query:
            query_string = query
        else:
            click.echo("Error: Please provide a query with --query or --saved, or list available with --list.", err=True)
            sys.exit(1)
        tasks = get_tasks(todo_filepath=filepath)
        parser = QueryParser()
        executor = QueryExecutor()
        ast = parser.parse(query_string)
        results = executor.execute(ast, tasks)
        if not results:
            click.echo("No tasks matched the query.")
            return
        display = ColorizedDisplay(config.colors_config)
        display.display_tasks(results)
    except Exception as e:
        click.echo(f"An unexpected error occurred: {type(e).__name__}: {e}", err=True)
        sys.exit(1)

@cli.command()
@click.argument('filepath', default=None)
@click.option('--tag', help='Filter tasks by tag')
def list(filepath, tag):
    \"\"\"List all tasks.\"\"\"
    if filepath is None:
        filepath = get_default_todo_path()
    try:
        config = Config(filepath)
        tasks = get_tasks(filepath, tag_filter=tag)
        if not tasks:
            click.echo("No tasks found.")
            return
        display = ColorizedDisplay(config.colors_config)
        display.display_tasks(tasks)
    except Exception as e:
        click.echo(click.style(f"Error listing tasks: {e}", fg='red'))
        sys.exit(1)

@cli.command()
@click.argument('description')
@click.argument('filepath', default=None)
def add(description, filepath):
    \"\"\"Add a new task.\"\"\"
    if filepath is None:
        filepath = get_default_todo_path()
    try:
        add_task(filepath, description)
        click.echo(f"✅ Added task: {description}")
    except Exception as e:
        click.echo(click.style(f"Error adding task: {e}", fg='red'))
        sys.exit(1)

@cli.command()
@click.argument('task_number', type=int)
@click.argument('filepath', default=None)
def done(task_number, filepath):
    \"\"\"Mark a task as completed.\"\"\"
    if filepath is None:
        filepath = get_default_todo_path()
    try:
        complete_task(filepath, task_number)
        click.echo(f"✅ Completed task {task_number}")
    except Exception as e:
        click.echo(click.style(f"Error completing task: {e}", fg='red'))
        sys.exit(1)

@cli.command()
@click.option('--fix', is_flag=True, help='Interactive mode to fix validation errors')
@click.option('--strict', is_flag=True, help='Use strict validation mode')
@click.argument('filepath', default=None)
def validate(fix, strict, filepath):
    \"\"\"Validate tasks for errors and mark invalid ones.\"\"\"
    if filepath is None:
        filepath = get_default_todo_path()
    try:
        config = Config(filepath=filepath)
        strict_mode = strict or config.defaults_config.get('strict_mode', False)
        validator = TaskValidator(strict_mode=strict_mode)
        tasks = get_tasks(filepath)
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
            click.echo("\\n🔧 Interactive fixing mode not yet implemented.\\n   Tasks have been marked with @@invalid for manual review.")
    except Exception as e:
        click.echo(click.style(f"Error validating tasks: {e}", fg='red'))
        sys.exit(1)

@cli.command()
@click.argument('filepath', default=None)
@click.option('--task-count', default=1000, type=int, help='Number of test tasks to generate')
@click.option('--profile', is_flag=True, help='Run detailed profiling')
def benchmark(filepath, task_count, profile):
    \"\"\"Run performance benchmarks on the task processing system.\"\"\"
    if filepath is None:
        filepath = get_default_todo_path()
    import tempfile
    import time
    from otm.core import get_tasks
    click.echo(f"🚀 Running performance benchmark with {task_count} tasks...")
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("###---todo---###\\n")
        for i in range(task_count):
            complexity = i % 3
            if complexity == 0:
                task = f"Simple task {i} @basic"
            elif complexity == 1:
                task = f"Medium task {i} @work @project{i//10} p:{(i % 3) + 1}"
            else:
                task = f"Complex task {i} @work @urgent p:{(i % 5) + 1} d:2025-12-{(i % 28) + 1:02d} parent:project{i//10}"
            f.write(f"{task}\\n")
        f.write("###---todo end---###\\n")
        f.write(\"\"\"###---ghosts---###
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
###---default values end---###
###---queries---###
###---queries end---###
###---colors---###
###---colors end---###
\"\"\")
        test_file = f.name
    try:
        start_time = time.time()
        tasks = get_tasks(test_file)
        duration = time.time() - start_time
        click.echo(f"✅ Processed {len(tasks)} tasks in {duration:.3f} seconds")
        click.echo(f"📊 Performance: {len(tasks)/duration:.1f} tasks/second")
        if duration < 1.0:
            click.echo(click.style("🚀 Excellent performance!", fg='green'))
        elif duration < 3.0:
            click.echo(click.style("✅ Good performance", fg='yellow'))
        else:
            click.echo(click.style("⚠️  Performance may need optimization", fg='red'))
        if profile:
            click.echo("\\n📈 Detailed profiling (requires cProfile):")
            import cProfile
            import pstats
            from io import StringIO
            pr = cProfile.Profile()
            pr.enable()
            get_tasks(test_file)
            pr.disable()
            s = StringIO()
            ps = pstats.Stats(pr, stream=s).sort_stats('cumulative')
            ps.print_stats(10)
            click.echo(s.getvalue())
    finally:
        os.unlink(test_file)

def main():
    \"\"\"Main entry point.\"\"\"
    cli()

if __name__ == '__main__':
    main()
"""

    # 3. Write the corrected content to the file
    try:
        with open(file_to_patch, 'w', encoding='utf-8') as f:
            f.write(corrected_content)
        print(f"✅ Successfully overwrote {file_to_patch} with corrected content.")
    except Exception as e:
        print(f"❌ An error occurred during file write: {e}")
        return

    # 4. Verify the fix by running the full test suite
    print("\n--- Verifying final fix by running the full test suite ---")
    try:
        result = subprocess.run(
            ["pytest", "-xvs"],
            capture_output=True, text=True, check=True
        )
        print("✅✅✅ SUCCESS! All tests were collected and passed.")
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print("❌ CRITICAL ERROR: Test verification failed.")
        print("There may be a non-syntax error in the code.")
        print(e.stdout)
        print(e.stderr)

if __name__ == "__main__":
    overwrite_and_fix_cli_file()
