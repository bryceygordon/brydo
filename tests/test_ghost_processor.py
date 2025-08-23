"""
Tests for the GhostCreationProcessor - Refactored with new fixtures.
Feature Unit 7.1 - Ghost Task Management
"""
import pytest
from datetime import date
from otm.processor import GhostCreationProcessor
from otm.task import Task
from otm.core import get_tasks
from tests.test_utils import (
    assert_task_has_attributes,
    create_task_with_defaults,
    assert_file_has_section
)

def test_ghost_processor_moves_recurring_task_to_ghost():
    """Tests that a regular task with r: rule is converted to a ghost task."""
    task = create_task_with_defaults(
        raw_line="Daily standup r:freq=daily",
        description="Daily standup",
        recurrence={"freq": "daily"}
    )
    
    processor = GhostCreationProcessor()
    processor.process([task])
    
    assert_task_has_attributes(task, is_ghost=True)
    assert task.recurrence == {"freq": "daily"}

def test_ghost_processor_spawns_if_due_today(mocked_today):
    """Tests that if a ghost task is due today, it spawns immediately."""
    task = create_task_with_defaults(
        raw_line="Daily review r:freq=daily",
        description="Daily review",
        recurrence={"freq": "daily"}
    )
    
    processor = GhostCreationProcessor()
    new_tasks = processor.process([task])
    
    assert task.is_ghost == True
    assert len(new_tasks) == 1
    assert_task_has_attributes(
        new_tasks[0],
        description="Daily review",
        is_ghost=False,
        due_date=mocked_today
    )

def test_ghost_processor_with_todo_file(todo_file_factory, mocked_today):
    """Integration test using a todo file."""
    content = """###---todo---###
Daily meeting r:freq=daily
Weekly review r:freq=weekly
Regular task
###---todo end---###
###---ghosts---###
###---ghosts end---###"""
    
    todo_file = todo_file_factory(content)
    tasks = get_tasks(str(todo_file))
    
    # Ghost tasks should have been created
    ghost_tasks = [t for t in tasks if t.is_ghost]
    assert len(ghost_tasks) == 2
    
    # Regular task should remain regular
    regular_tasks = [t for t in tasks if not t.is_ghost and "Regular task" in t.description]
    assert len(regular_tasks) == 1

def test_ghost_children_spawn_with_parent(todo_file_factory, mocked_today):
    """Test that ghost task children spawn with their parent."""
    content = """###---todo---###
Project review r:freq=weekly
    - Review code
    - Update docs
###---todo end---###"""
    
    todo_file = todo_file_factory(content)
    tasks = get_tasks(str(todo_file))
    
    # Find spawned project
    project = next((t for t in tasks if "Project review" in t.description 
                   and not t.is_ghost), None)
    assert project is not None
    assert len(project.children) == 2

def test_child_dates_adjust_relative_to_parent(todo_file_factory, mocked_today):
    """Test that child due dates adjust relative to parent spawn."""
    content = """###---todo---###
Project alpha r:freq=weekly d:2025-08-20
    Task 1 d:2025-08-21
    Task 2 d:2025-08-22
###---todo end---###"""
    
    todo_file = todo_file_factory(content)
    tasks = get_tasks(str(todo_file))
    
    # Children should maintain 1 and 2 day offsets from parent
    parent = next(t for t in tasks if "Project alpha" in t.description and not t.is_ghost)
    child1 = next(t for t in parent.children if "Task 1" in t.description)
    child2 = next(t for t in parent.children if "Task 2" in t.description)
    
    assert child1.due_date == date(2025, 8, 23)  # Parent + 1 day
    assert child2.due_date == date(2025, 8, 24)  # Parent + 2 days
