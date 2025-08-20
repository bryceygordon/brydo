"""
Tests for advanced recurrence parsing and processing.
"""
from src.parser import Parser

def test_key_value_recurrence_parsing():
    """
    Tests that the parser correctly extracts key-value recurrence rules.
    """
    parser = Parser()
    task = parser._parse_line("Weekly meeting r:freq=weekly;by=thursday", is_ghost=True)
    
    assert isinstance(task.recurrence, dict)
    assert task.recurrence.get("freq") == "weekly"
    assert task.recurrence.get("by") == "thursday"
    assert task.description == "Weekly meeting"
