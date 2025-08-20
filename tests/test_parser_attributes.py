"""
Tests for the attribute parsing capabilities of the Parser class.
"""
from src.parser import Parser

def test_parser_handles_task_numbers():
    """
    Tests that the parser correctly extracts a task number.
    """
    parser = Parser()
    task = parser._parse_line("123 this is a numbered task")
    assert task.number == 123
    assert task.description == "this is a numbered task"

def test_parser_handles_tags():
    """
    Tests that the parser correctly extracts tags from anywhere in the line.
    """
    parser = Parser()
    task = parser._parse_line("A task with @one and @two tags")
    assert task.tags == ["one", "two"]
    assert task.description == "A task with and tags"

def test_parser_handles_priority_bangs():
    """
    Tests that the parser correctly handles trailing '!' for priority.
    """
    parser = Parser()
    task = parser._parse_line("This is an important task !!!")
    assert task.priority == 3
    assert task.description == "This is an important task"
    
    task_no_space = parser._parse_line("This has no priority!")
    assert task_no_space.priority == 0
    assert task_no_space.description == "This has no priority!"

def test_parser_handles_priority_p_format():
    """
    Tests that the parser correctly handles the p:XX priority format.
    """
    parser = Parser()
    task = parser._parse_line("A task with explicit priority p:5")
    assert task.priority == 5
    assert task.description == "A task with explicit priority"

def test_parser_handles_all_attributes_together():
    """
    Tests that the parser handles a complex line with multiple attributes.
    """
    parser = Parser()
    line = "x 42 A complex @tagged task with priority p:10 !!"
    # Note: p: takes precedence over bangs in our current implementation
    task = parser._parse_line(line)

    assert task.is_completed is True
    assert task.number == 42
    assert task.tags == ["tagged"]
    assert task.priority == 10
    assert task.description == "A complex task with priority !!"

