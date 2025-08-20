#!/usr/bin/env python3
"""
Brydo Task Manager (otm)

A feature-rich, text-file-based task manager.
"""
import click
from src.core import process_tasks, get_tasks, add_task, complete_task
from src.display import display_tasks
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
    Process the todo.txt file (sort, add dates, etc.).
    """
    click.echo(f"Processing {filepath}...")
    process_tasks(todo_filepath=filepath)
    click.echo("✅ Done.")

@cli.command()
@click.option('--file', '-f', 'filepath', default='todo.txt', help='Path to the todo.txt file.')
@click.option('--tag', '-t', help='Filter tasks by a specific tag.')
def list(filepath, tag):
    """
    List and filter tasks without modifying the file.
    """
    tasks = get_tasks(todo_filepath=filepath, tag_filter=tag)
    display_tasks(tasks)

@cli.command()
@click.argument('description')
@click.option('--file', '-f', 'filepath', default='todo.txt', help='Path to the todo.txt file.')
def add(description, filepath):
    """
    Add a new task.
    """
    add_task(filepath, description)
    click.echo(f"Added task: '{description}'")

@cli.command()
@click.argument('task_number', type=int)
@click.option('--file', '-f', 'filepath', default='todo.txt', help='Path to the todo.txt file.')
def done(task_number, filepath):
    """
    Mark a task as done.
    """
    complete_task(filepath, task_number)
    click.echo(f"Marked task #{task_number} as done.")


if __name__ == '__main__':
    cli()
