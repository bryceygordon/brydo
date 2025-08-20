"""
Tests for advanced recurrence parsing and processing.
"""
from datetime import date, timedelta
from src.parser import Parser
from src.processor import RecurrenceProcessor
from src.task import Task

def test_key_value_recurrence_parsing():
    """
    Tests that the parser correctly extracts key-value recurrence rules.
    """
    parser = Parser()
    task = parser._parse_line("Weekly meeting r:freq=weekly;byday=TH", is_ghost=True)
    
    assert isinstance(task.recurrence, dict)
    assert task.recurrence.get("freq") == "weekly"
    assert task.recurrence.get("byday") == "TH"
    assert task.description == "Weekly meeting"

def test_recurrence_spawning_and_updating(mocker):
    """
    Tests that a new task is spawned and the ghost's date is updated.
    """
    today = date(2025, 8, 20) # A Wednesday
    # CORRECTED MOCK: Patch 'date' within the processor's namespace
    mock_date = mocker.patch('src.processor.date')
    mock_date.today.return_value = today

    # This ghost task was due last Friday, so it should spawn a task
    ghost_task = Task(
        raw_line="Clean kitchen r:freq=weekly;byday=FR",
        description="Clean kitchen",
        is_ghost=True,
        recurrence={"freq": "weekly", "byday": "FR"}, # Every Friday
        next_recurrence_date=date(2025, 8, 15) # Last Friday (due)
    )
    
    processor = RecurrenceProcessor()
    new_tasks = processor.process([ghost_task])

    # 1. A new task should be spawned for last Friday
    assert len(new_tasks) == 1
    spawned_task = new_tasks[0]
    assert spawned_task.description == "Clean kitchen"
    assert spawned_task.due_date == date(2025, 8, 15)
    assert spawned_task.is_ghost is False

    # 2. The ghost's next_recurrence_date should be updated to this coming Friday
    assert ghost_task.next_recurrence_date == date(2025, 8, 22)

def test_initial_recurrence_date_setting(mocker):
    """
    Tests that a ghost task with no rd: gets its first date calculated correctly.
    """
    today = date(2025, 8, 20) # A Wednesday
    # CORRECTED MOCK: Patch 'date' within the processor's namespace
    mock_date = mocker.patch('src.processor.date')
    mock_date.today.return_value = today

    ghost_task = Task(
        raw_line="Plan weekend r:freq=weekly;byday=TH",
        description="Plan weekend",
        is_ghost=True,
        recurrence={"freq": "weekly", "byday": "TH"}, # Every Thursday
        next_recurrence_date=None # Should be set by the processor
    )
    
    processor = RecurrenceProcessor()
    processor.process([ghost_task])

    # The next Thursday from Wed, Aug 20 is Aug 21.
    assert ghost_task.next_recurrence_date == date(2025, 8, 21)

