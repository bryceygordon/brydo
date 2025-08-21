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
