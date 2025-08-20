"""
Tests for the Sorter class in src.sorter.
"""
from datetime import date
from src.task import Task
from src.sorter import Sorter

def test_task_sorting_logic():
    """
    Tests sorting by priority, due date, and then creation date.
    """
    # Create a set of unsorted tasks
    task_a = Task(raw_line="p1d2c2", description="p1d2c2", priority=1, due_date=date(2025, 8, 22), creation_date=date(2025, 8, 2))
    task_b = Task(raw_line="p2", description="p2", priority=2, creation_date=date(2025, 8, 3))
    task_c = Task(raw_line="p1d1c2", description="p1d1c2", priority=1, due_date=date(2025, 8, 21), creation_date=date(2025, 8, 2))
    task_d = Task(raw_line="p1d1c1", description="p1d1c1", priority=1, due_date=date(2025, 8, 21), creation_date=date(2025, 8, 1))

    tasks = [task_a, task_b, task_c, task_d]
    sorter = Sorter()
    sorted_tasks = sorter.sort_tasks(tasks)

    expected_order = [
        "p2",     # Highest priority
        "p1d1c1", # Same priority, same due date, older creation date
        "p1d1c2", # Same priority, same due date, newer creation date
        "p1d2c2", # Same priority, later due date
    ]
    actual_order = [t.description for t in sorted_tasks]
    assert actual_order == expected_order
