"""
Tests for the attribute parsing capabilities of the Parser class.
"""
from datetime import date
from otm.parser import Parser

def test_parser_handles_task_numbers():
    tasks = Parser().parse_lines(["123 this is a numbered task"])
    assert tasks[0].number == 123
    assert tasks[0].description == "this is a numbered task"
