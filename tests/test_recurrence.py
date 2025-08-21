"""
Tests for advanced recurrence parsing and processing.
"""
from datetime import date
from otm.parser import Parser
from otm.processor import RecurrenceProcessor
from otm.task import Task

def test_recurrence_spawning_and_updating(mocker):
    # ROBUST MOCKING PATTERN
    today = date(2025, 8, 20)
    mocked_date = mocker.patch('otm.processor.date')
    mocked_date.today.return_value = today

    ghost_task = Task(raw_line="Clean kitchen r:freq=weekly;byday=FR", description="Clean kitchen", is_ghost=True, recurrence={"freq": "weekly", "byday": "FR"}, next_recurrence_date=date(2025, 8, 15))
    processor = RecurrenceProcessor()
    new_tasks = processor.process([ghost_task])
    assert len(new_tasks) == 1
    assert ghost_task.next_recurrence_date == date(2025, 8, 22)
