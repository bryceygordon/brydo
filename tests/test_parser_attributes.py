"""
Tests for the attribute parsing capabilities of the Parser class.
"""
from datetime import date
from src.parser import Parser

# ... (previous tests for number, tags, priority remain the same)

def test_parser_handles_task_numbers():
    parser = Parser()
    task = parser._parse_line("123 this is a numbered task")
    assert task.number == 123
    assert task.description == "this is a numbered task"

def test_parser_handles_tags():
    parser = Parser()
    task = parser._parse_line("A task with @one and @two tags")
    assert task.tags == ["one", "two"]
    assert task.description == "A task with and tags"

def test_parser_handles_priority_bangs():
    parser = Parser()
    task = parser._parse_line("This is an important task !!!")
    assert task.priority == 3
    assert task.description == "This is an important task"

def test_parser_handles_priority_p_format():
    parser = Parser()
    task = parser._parse_line("A task with explicit priority p:5")
    assert task.priority == 5
    assert task.description == "A task with explicit priority"

def test_parser_handles_due_date():
    parser = Parser()
    task = parser._parse_line("A task with a deadline d:2025-12-25")
    assert task.due_date == date(2025, 12, 25)
    assert task.description == "A task with a deadline"

def test_parser_handles_start_date():
    parser = Parser()
    task = parser._parse_line("A future task s:2026-01-31")
    assert task.start_date == date(2026, 1, 31)
    assert task.description == "A future task"

def test_parser_handles_creation_date():
    """
    Tests that the parser correctly handles the c:YYYY-MM-DD format.
    """
    parser = Parser()
    task = parser._parse_line("An old task c:2024-01-01")
    assert task.creation_date == date(2024, 1, 1)
    assert task.description == "An old task"

def test_parser_assigns_creation_date_if_missing(mocker):
    """
    Tests that the parser assigns today's date if c: is missing.
    """
    # Define the date we want to simulate
    mock_today = date(2025, 8, 20)
    
    # Patch the entire 'date' class within the 'src.parser' module's namespace
    mock_date = mocker.patch('src.parser.date')
    
    # Configure the 'today' method on our mocked class to return our date
    mock_date.today.return_value = mock_today
    
    parser = Parser()
    task = parser._parse_line("A brand new task")
    
    # Assert that the task's creation date is the one from our mock
    assert task.creation_date == mock_today
