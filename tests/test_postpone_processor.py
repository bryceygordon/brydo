"""
Tests for the PostponeProcessor.
"""
from datetime import date
from otm.core import get_tasks

def test_postpone_task_with_default_duration(tmp_path):
    """
    Tests that a 'p ' prefix on a task postpones its due date by the
    default duration specified in the config.
    """
    todo_content = """
###---todo---###
p A task to postpone d:2025-09-01
###---todo end---###
###---default values---###
postpone: 7d
###---default values end---###
"""
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text(todo_content)

    tasks = get_tasks(todo_filepath=str(todo_file))

    postponed_task = next(t for t in tasks if "A task to postpone" in t.description)

    assert postponed_task.due_date == date(2025, 9, 8)
    assert postponed_task.description == "A task to postpone"
