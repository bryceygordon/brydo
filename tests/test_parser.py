"""
Tests for the Parser class in otm/parser.py.
"""
from otm.parser import Parser

def test_parser_handles_basic_tasks():
    raw_lines = ["this is a normal task", "x this is a completed task", "    this is an indented task"]
    parser = Parser()
    tasks = parser.parse_lines(raw_lines)
    assert len(tasks) == 3
    assert tasks[0].description == "this is a normal task"
    assert tasks[1].is_completed is True
    assert tasks[2].indentation_level == 1

def test_parser_strips_tags_from_middle_of_string_correctly():
    """
    Tests that tags are stripped from the middle of a description
    without consuming the space before them. The parser correctly identifies
    `@a` as a tag and removes it, leaving the rest of the description intact.
    """
    raw_lines = ["this is @a test of the tag parser"]
    parser = Parser()
    tasks = parser.parse_lines(raw_lines)
    assert tasks[0].description == "this is test of the tag parser"
    assert "a" in tasks[0].tags
