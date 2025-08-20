# src/display.py
"""
Handles the presentation of tasks and other info to the terminal using Rich.
"""
from typing import List
from rich.console import Console
from src.task import Task

console = Console()

def display_tasks(tasks: List[Task]):
    """
    Displays a list of tasks in a formatted way.
    (This will be expanded later with colors and tables).
    """
    console.print(f"[bold green]Found {len(tasks)} tasks.[/bold green]")
    for task in tasks:
        # A simple representation for now
        console.print(f"- {task.description}")

