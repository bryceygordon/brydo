"""
Tests for the Sorter class in otm.sorter.
"""
from datetime import date
from otm.task import Task
from otm.sorter import Sorter

def test_task_sorting_logic():
    task_a = Task(raw_line="p1d2c2", description="p1d2c2", priority=1, due_date=date(2025, 8, 22), creation_date=date(2025, 8, 2))
    task_b = Task(raw_line="p2", description="p2", priority=2, creation_date=date(2025, 8, 3))
    tasks = [task_a, task_b]
    sorted_tasks = Sorter().sort_tasks(tasks)
    assert [t.description for t in sorted_tasks] == ["p2", "p1d2c2"]
