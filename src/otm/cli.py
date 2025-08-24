#!/usr/bin/env python3
"""
Brydo Task Manager (otm)

A feature-rich, text-file-based task manager.
"""
import click
import os
from otm.core import process_tasks, get_tasks, add_task, complete_task
from otm.display import display_tasks
from otm.logger import setup_logging

setup_logging()

def get_default_filepath():
    """Returns the default todo file path."""
    return os.path.expanduser('~/todo.txt')

BOILERPLATE_CONTENT = """###---todo---###
1 Welcome to brydo!
    This is a sub-task. Complete it to complete the parent task.
x A completed task @done
###---todo end---###
###---ghosts---###
A daily recurring task r:freq=daily
###---ghosts end---###
"""

@click.group()
def cli():
    """Brydo Task Manager."""
    pass

@cli.command()
@click.option('--file', '-f', 'filepath', default=None, help='Path to the todo file.')
@click.option('--backup', is_flag=True, help='Create a .bak backup before processing.')
def process(filepath, backup):
    filepath = filepath or get_default_filepath()
    click.echo(f"Processing {filepath}...")
    process_tasks(todo_filepath=filepath, backup=backup)
    click.echo("✅ Done.")

@cli.command()
@click.option('--file', '-f', 'filepath', default=None, help='Path to the todo file.')
@click.option('--tag', '-t', help='Filter tasks by a specific tag.')
def list(filepath, tag):
    filepath = filepath or get_default_filepath()
    tasks = get_tasks(todo_filepath=filepath, tag_filter=tag)
    display_tasks(tasks)

@cli.command()
@click.argument('description')
@click.option('--file', '-f', 'filepath', default=None, help='Path to the todo file.')
def add(description, filepath):
    filepath = filepath or get_default_filepath()
    add_task(filepath, description)
    click.echo(f"Added task: '{description}'")

@cli.command()
@click.argument('task_number', type=int)
@click.option('--file', '-f', 'filepath', default=None, help='Path to the todo file.')
def done(task_number, filepath):
    filepath = filepath or get_default_filepath()
    complete_task(filepath, task_number)
    click.echo(f"Marked task #{task_number} as done.")

@cli.command()
@click.option('--file', '-f', 'filepath', default=None, help="Path for the new todo file.")
def init(filepath):
    filepath = filepath or get_default_filepath()
    if os.path.exists(filepath):
        click.echo(f"'{filepath}' already exists. No action taken.")
    else:
        os.makedirs(os.path.dirname(filepath) or '.', exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(BOILERPLATE_CONTENT)
        click.echo(f"✅ Created a new file at '{filepath}'.")

if __name__ == '__main__':
    cli()


@cli.command()
@click.option('--query', '-q', help='SQL-like query string to execute')
@click.option('--saved', '-s', help='Name of saved query to execute')
@click.option('--list', 'list_queries', is_flag=True, help='List all available saved queries')
def query(query, saved, list_queries):
    """Execute advanced queries against tasks."""
    try:
        # Load tasks using the existing get_tasks function
        from otm.core import get_tasks
        from otm.config import Config
        from otm.query import QueryParser, QueryExecutor, SavedQueryManager
        from otm.display import display_tasks
        
        tasks = get_tasks('todo.txt')
        config = Config('todo.txt')
        
        # Handle --list flag
        if list_queries:
            if not config.queries_config:
                click.echo("No saved queries found.")
                click.echo("Add queries to your todo.txt file in a ###---queries---### section.")
                return
            
            click.echo("Available saved queries:")
            saved_manager = SavedQueryManager(config.queries_config)
            for query_name in saved_manager.list_queries():
                description = saved_manager.get_description(query_name)
                click.echo(f"  {query_name}: {description}")
            return
        
        # Validate input - exactly one of --query or --saved must be provided
        if not query and not saved:
            click.echo("Error: Must specify either --query or --saved option.")
            click.echo("Use 'bd query --help' for usage information.")
            return
        
        if query and saved:
            click.echo("Error: Cannot specify both --query and --saved options.")
            click.echo("Use 'bd query --help' for usage information.")
            return
        
        # Get the query string
        if saved:
            # Use saved query
            if not config.queries_config:
                click.echo("Error: No saved queries found in configuration.")
                return
            
            saved_manager = SavedQueryManager(config.queries_config)
            try:
                query_string = saved_manager.get_query(saved)
                click.echo(f"Executing saved query '{saved}': {saved_manager.get_description(saved)}")
            except KeyError as e:
                click.echo(f"Error: {e}")
                return
        else:
            # Use direct query
            query_string = query
            click.echo(f"Executing query: {query_string}")
        
        # Parse and execute the query
        query_parser = QueryParser()
        query_executor = QueryExecutor()
        
        try:
            query_ast = query_parser.parse(query_string)
            results = query_executor.execute(query_ast, tasks)
            
            # Display results
            if results:
                click.echo(f"\nFound {len(results)} matching task(s):")
                click.echo("-" * 40)
                display_tasks(results)
            else:
                click.echo("\nNo tasks match the query.")
        
        except Exception as e:
            click.echo(f"Error executing query: {e}")
            click.echo("Check your query syntax and try again.")
    
    except Exception as e:
        click.echo(f"Error: {e}")

