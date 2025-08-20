"""
Tests for the Composer class in src/composer.
"""
from datetime import date
from src.task import Task
from src.composer import Composer

def test_compose_line():
    """
    Tests that the composer correctly formats a complex task back into a string.
    """
    task = Task(
        raw_line="", # Not needed for composing
        description="A complex task",
        is_completed=True,
        number=42,
        tags=["tagged", "important"],
        priority=10,
        creation_date=date(2025, 8, 1),
        start_date=date(2025, 8, 20),
        due_date=date(2025, 8, 27),
        indentation_level=1
    )

    composer = Composer()
    composed_line = composer._compose_line(task)
    
    expected_line = "    x 42 A complex task @tagged @important p:10 c:2025-08-01 s:2025-08-20 d:2025-08-27"
    assert composed_line == expected_line

def test_compose_minimal_task():
    """
    Tests composing a task with only a description.
    """
    task = Task(
        raw_line="",
        description="A minimal task",
        creation_date=date(2025, 8, 20) # Parser adds this automatically
    )
    
    composer = Composer()
    composed_line = composer._compose_line(task)
    
    expected_line = "A minimal task c:2025-08-20"
    assert composed_line == expected_line

