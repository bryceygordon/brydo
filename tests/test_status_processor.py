"""
Tests for the StatusProcessor class.
"""
from datetime import date, timedelta
from src.task import Task
from src.processor import StatusProcessor

def create_task(raw_line, description, due_date=None, start_date=None):
    """Helper function to create a task for testing."""
    return Task(raw_line=raw_line, description=description, due_date=due_date, start_date=start_date)

def test_date_based_statuses():
    """
    Tests that @@overdue, @@due, and @@upcoming are applied correctly.
    """
    today = date.today()
    yesterday = today - timedelta(days=1)
    tomorrow = today + timedelta(days=1)

    overdue_task = create_task("overdue", "overdue", due_date=yesterday)
    due_task = create_task("due", "due", due_date=today)
    upcoming_task = create_task("upcoming", "upcoming", due_date=tomorrow)
    
    tasks = [overdue_task, due_task, upcoming_task]
    processor = StatusProcessor()
    processor.process(tasks)

    assert "@@overdue" in overdue_task.virtual_tags
    assert "@@due" in due_task.virtual_tags
    assert "@@upcoming" in upcoming_task.virtual_tags

def test_notyet_status():
    """
    Tests that @@notyet is applied for tasks with a future start date.
    """
    tomorrow = date.today() + timedelta(days=1)
    task = create_task("notyet", "notyet", start_date=tomorrow)
    
    processor = StatusProcessor()
    processor.process([task])
    
    assert "@@notyet" in task.virtual_tags

def test_prefix_based_statuses():
    """
    Tests that w and n prefixes are correctly processed.
    """
    waiting_task = create_task("w waiting task", "w waiting task")
    no_task = create_task("n not doing this", "n not doing this")
    
    tasks = [waiting_task, no_task]
    processor = StatusProcessor()
    processor.process(tasks)

    # Check for virtual tags
    assert "@@waiting" in waiting_task.virtual_tags
    assert "@@no" in no_task.virtual_tags
    
    # Check that prefixes are removed from the final description
    assert waiting_task.description == "waiting task"
    assert no_task.description == "not doing this"

