# src/display.py
"""
Handles the presentation of tasks and other info to the terminal using Rich.
"""
from typing import List
from rich.console import Console
from rich.table import Table
# --- CORRECTED IMPORT ---
from otm.task import Task

console = Console()

def display_tasks(tasks: List[Task]):
    """
    Displays a list of tasks in a Rich table format.
    """
    if not tasks:
        console.print("[yellow]No tasks to display.[/yellow]")
        return

    table = Table(title="Tasks")
    table.add_column("#", justify="right", style="cyan", no_wrap=True)
    table.add_column("Description", style="magenta")
    table.add_column("Tags", justify="left", style="green")

    for task in tasks:
        # Format tags for display
        tags_str = ", ".join([f"@{tag}" for tag in task.tags])
        
        table.add_row(
            str(task.number) if task.number else "-",
            task.description,
            tags_str
        )
    
    console.print(table)
