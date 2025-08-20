#!/usr/bin/env python3
"""
Brydo Task Manager (otm)

A feature-rich, text-file-based task manager.
"""
import click
from src.core import process_tasks
from src.logger import setup_logging

# Set up logging at the very start
setup_logging()

@click.group()
def cli():
    """Brydo Task Manager."""
    pass

@cli.command()
@click.option('--file', '-f', 'filepath', default='todo.txt', help='Path to the todo.txt file.')
def process(filepath):
    """
    Process the todo.txt file.

    This command reads the tasks, applies all processing and sorting rules,
    and writes the changes back to the file.
    """
    click.echo(f"Processing {filepath}...")
    process_tasks(todo_filepath=filepath)
    click.echo("✅ Done.")

if __name__ == '__main__':
    cli()
