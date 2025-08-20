"""
Tests for the attribute parsing capabilities of the Parser class.
"""
from datetime import date
from src.parser import Parser

def test_parser_handles_task_numbers():
    parser = Parser()
    tasks = parser.parse_lines(["123 this is a numbered task"])
    assert tasks[0].number == 123
    assert tasks[0].description == "this is a numbered task"

def test_parser_handles_tags():
    parser = Parser()
    tasks = parser.parse_lines(["A task with @one and @two tags"])
    assert tasks[0].tags == ["one", "two"]
    assert tasks[0].description == "A task with and tags"

def test_parser_handles_priority_bangs():
    parser = Parser()
    tasks = parser.parse_lines(["This is an important task !!!"])
    assert tasks[0].priority == 3
    assert tasks[0].description == "This is an important task"

def test_parser_handles_priority_p_format():
    parser = Parser()
    tasks = parser.parse_lines(["A task with explicit priority p:5"])
    assert tasks[0].priority == 5
    assert tasks[0].description == "A task with explicit priority"

def test_parser_handles_due_date():
    parser = Parser()
    tasks = parser.parse_lines(["A task with a deadline d:2025-12-25"])
    assert tasks[0].due_date == date(2025, 12, 25)

def test_parser_handles_start_date():
    parser = Parser()
    tasks = parser.parse_lines(["A future task s:2026-01-31"])
    assert tasks[0].start_date == date(2026, 1, 31)

def test_parser_handles_creation_date():
    parser = Parser()
    tasks = parser.parse_lines(["An old task c:2024-01-01"])
    assert tasks[0].creation_date == date(2024, 1, 1)

def test_parser_assigns_creation_date_if_missing(mocker):
    """
    Tests that the parser assigns today's date if c: is missing.
    """
    # CORRECTED MOCK: Apply the robust pattern for mocking date
    mock_today = date(2025, 8, 20)
    mock_date = mocker.patch('src.parser.date')
    mock_date.today.return_value = mock_today
    
    parser = Parser()
    tasks = parser.parse_lines(["A brand new task"])
    assert tasks[0].creation_date == mock_today
