"""
Tests for project hierarchy parsing and status processing.
"""
from src.parser import Parser
from src.processor import ProjectProcessor

def test_project_hierarchy_parsing():
    raw_lines = [
        "1 Project A",
        "    1.1 Subtask 1",
        "    1.2 Subtask 2",
        "        1.2.1 Sub-subtask",
        "2 Project B",
    ]
    parser = Parser()
    # CORRECTED CALL
    tasks = parser.parse_lines(raw_lines)
    project_a = next(t for t in tasks if "Project A" in t.description)
    subtask_1 = next(t for t in tasks if "Subtask 1" in t.description)
    sub_subtask = next(t for t in tasks if "Sub-subtask" in t.description)
    project_b = next(t for t in tasks if "Project B" in t.description)
    assert len(project_a.children) == 2
    assert subtask_1.parent == project_a
    assert sub_subtask.parent.description == "1.2 Subtask 2"

def test_project_blocking_status():
    parser = Parser()
    raw_lines = [
        "Project Parent",
        "    x Completed Child",
        "    Uncompleted Child",
    ]
    # CORRECTED CALL
    tasks = parser.parse_lines(raw_lines)
    parent, completed_child, uncompleted_child = tasks[0], tasks[1], tasks[2]
    processor = ProjectProcessor()
    processor.process(tasks)
    assert "@@blocked" in parent.virtual_tags
    assert "@@blocking" not in completed_child.virtual_tags
    assert "@@blocking" in uncompleted_child.virtual_tags
