"""
Tests for the StatusProcessor class.
"""
from datetime import date, timedelta
from otm.task import Task
from otm.processor import StatusProcessor

def test_date_based_statuses():
    today = date.today()
    overdue_task = Task(raw_line="overdue", description="overdue", due_date=today - timedelta(days=1))
    processor = StatusProcessor()
    processor.process([overdue_task])
    assert "@@overdue" in overdue_task.virtual_tags
