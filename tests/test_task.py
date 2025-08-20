"""
Tests for the Task class in src.task.
"""
from src.task import Task

def test_task_instantiation():
    """
    Tests that a Task object can be created with default values.
    """
    raw_line = "this is a basic task"
    task = Task(raw_line=raw_line, description="this is a basic task")

    assert task.raw_line == raw_line
    assert task.description == "this is a basic task"
    assert task.number is None
    assert task.is_completed is False
    assert task.priority == 0
    assert task.due_date is None
    assert task.tags == []
    assert task.virtual_tags == []
    assert task.indentation_level == 0
    assert task.parent is None

