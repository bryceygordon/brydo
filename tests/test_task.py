"""
Tests for the Task class in otm.task.
"""
from otm.task import Task

def test_task_instantiation():
    task = Task(raw_line="this is a basic task", description="this is a basic task")
    assert task.raw_line == "this is a basic task"
    assert task.is_completed is False
    assert task.priority == 0
