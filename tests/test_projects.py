"""
Tests for project hierarchy parsing and status processing.
"""
from src.parser import Parser
from src.processor import ProjectProcessor

def test_project_hierarchy_parsing():
    """
    Tests that the parser correctly builds parent-child relationships.
    """
    raw_lines = [
        "1 Project A",
        "    1.1 Subtask 1",
        "    1.2 Subtask 2",
        "        1.2.1 Sub-subtask",
        "2 Project B",
    ]
    parser = Parser()
    tasks = parser.parse_lines(raw_lines)

    # Find the tasks by description for assertion
    project_a = next(t for t in tasks if "Project A" in t.description)
    subtask_1 = next(t for t in tasks if "Subtask 1" in t.description)
    sub_subtask = next(t for t in tasks if "Sub-subtask" in t.description)
    project_b = next(t for t in tasks if "Project B" in t.description)

    assert len(project_a.children) == 2
    assert subtask_1.parent == project_a
    assert len(subtask_1.children) == 0
    assert sub_subtask.parent.description == "1.2 Subtask 2"
    assert project_b.parent is None

def test_project_blocking_status():
    """
    Tests that the ProjectProcessor correctly applies blocking statuses.
    """
    # Create a simple project structure manually
    parser = Parser()
    raw_lines = [
        "Project Parent",
        "    x Completed Child",
        "    Uncompleted Child",
    ]
    tasks = parser.parse_lines(raw_lines)
    parent, completed_child, uncompleted_child = tasks[0], tasks[1], tasks[2]

    # Process the tasks
    processor = ProjectProcessor()
    processor.process(tasks)

    assert "@@blocked" in parent.virtual_tags
    assert "@@blocking" not in completed_child.virtual_tags # Completed tasks don't block
    assert "@@blocking" in uncompleted_child.virtual_tags
