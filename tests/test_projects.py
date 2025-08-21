"""
Tests for project hierarchy parsing and status processing.
"""
from otm.parser import Parser
from otm.processor import ProjectProcessor

def test_project_hierarchy_parsing():
    raw_lines = ["1 Project A", "    1.1 Subtask 1"]
    tasks = Parser().parse_lines(raw_lines)
    project_a = tasks[0]
    subtask_1 = tasks[1]
    assert len(project_a.children) == 1
    assert subtask_1.parent == project_a
