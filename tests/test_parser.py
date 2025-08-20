"""
Tests for the Parser class in src.parser.
"""
from src.parser import Parser

def test_parser_handles_basic_tasks():
    """
    Tests that the parser correctly handles simple, completed, and indented tasks.
    """
    raw_lines = [
        "this is a normal task",
        "x this is a completed task",
        "    this is an indented task"
    ]
    parser = Parser()
    tasks = parser.parse_lines(raw_lines)

    assert len(tasks) == 3

    # Test normal task
    assert tasks[0].description == "this is a normal task"
    assert tasks[0].is_completed is False
    assert tasks[0].indentation_level == 0

    # Test completed task
    assert tasks[1].description == "this is a completed task"
    assert tasks[1].is_completed is True
    assert tasks[1].indentation_level == 0

    # Test indented task
    assert tasks[2].description == "this is an indented task"
    assert tasks[2].is_completed is False
    assert tasks[2].indentation_level == 1
