#!/usr/bin/env python3
"""
refactor_tests.py - Implement centralized test fixtures
"""
import os
import textwrap

def create_conftest():
    """Create the centralized conftest.py with shared fixtures"""
    
    conftest_content = '''\
"""
Shared pytest fixtures for the Brydo test suite.
"""
import pytest
import os
from datetime import date
from pathlib import Path
from otm.config import Config
from otm.task import Task

@pytest.fixture
def todo_file_factory(tmp_path):
    """Factory fixture for creating test todo.txt files with specified content."""
    def _create_todo_file(content, filename="todo.txt"):
        todo_file = tmp_path / filename
        if not content.startswith("###---"):
            # Wrap raw content in proper sections
            content = f"""###---todo---###
{content}
###---todo end---###"""
        todo_file.write_text(content)
        return todo_file
    return _create_todo_file

@pytest.fixture
def mocked_today(mocker):
    """Provides a consistent mocked date for testing."""
    mock_date = date(2025, 8, 22)
    
    # Mock in all necessary modules
    for module in ['otm.parser', 'otm.processor', 'otm.core']:
        mocked = mocker.patch(f'{module}.date')
        mocked.today.return_value = mock_date
    
    return mock_date

@pytest.fixture
def sample_tasks():
    """Provides a set of sample tasks for testing."""
    return [
        Task(raw_line="1 Simple task", description="Simple task", number=1),
        Task(raw_line="2 Task with @tag", description="Task with", tags=["tag"], number=2),
        Task(raw_line="3 High priority !!!", description="High priority", priority=3, number=3),
        Task(raw_line="x 4 Completed task", description="Completed task", 
             is_completed=True, number=4),
    ]

@pytest.fixture
def sample_todo_content():
    """Provides sample todo.txt content for testing."""
    return """###---todo---###
1 First task @work
2 Second task p:2
    2.1 Subtask of second
x 3 Completed task
###---todo end---###
###---ghosts---###
Daily standup r:freq=daily
###---ghosts end---###
###---constructors---###
daily:
  str: "Daily"
  freq: "daily"
  tags: "@routine"
###---constructors end---###
###---default values---###
postpone: 7d
priority: 1
###---default values end---###"""

@pytest.fixture
def temp_backup(tmp_path):
    """Manages temporary backup files for testing."""
    backup_dir = tmp_path / "backups"
    backup_dir.mkdir()
    
    def _backup(filepath):
        import shutil
        backup_path = backup_dir / f"{Path(filepath).name}.bak"
        shutil.copy2(filepath, backup_path)
        return backup_path
    
    return _backup
'''
    
    conftest_path = 'tests/conftest.py'
    print(f"Creating {conftest_path}...")
    
    with open(conftest_path, 'w') as f:
        f.write(conftest_content)
    
    print(f"✅ Created {conftest_path}")
    return conftest_path

def refactor_test_file():
    """Refactor an existing test file to use the new fixtures"""
    
    test_path = 'tests/test_ghost_processor.py'
    
    print(f"Refactoring {test_path}...")
    
    refactored_content = '''\
"""
Tests for the GhostCreationProcessor - Refactored to use shared fixtures.
"""
from otm.processor import GhostCreationProcessor
from otm.task import Task
from otm.core import get_tasks

def test_ghost_processor_moves_recurring_task_to_ghost():
    """Tests that a regular task with r: rule is converted to a ghost task."""
    task = Task(
        raw_line="Daily standup r:freq=daily",
        description="Daily standup",
        recurrence={"freq": "daily"},
        is_ghost=False
    )
    
    processor = GhostCreationProcessor()
    processor.process([task])
    
    assert task.is_ghost == True
    assert task.recurrence == {"freq": "daily"}

def test_ghost_processor_spawns_if_due_today(mocked_today):
    """Tests that if a ghost task is due today, it spawns immediately."""
    task = Task(
        raw_line="Daily review r:freq=daily",
        description="Daily review",
        recurrence={"freq": "daily"},
        is_ghost=False
    )
    
    processor = GhostCreationProcessor()
    new_tasks = processor.process([task])
    
    assert task.is_ghost == True
    assert len(new_tasks) == 1
    assert new_tasks[0].description == "Daily review"
    assert new_tasks[0].is_ghost == False
    assert new_tasks[0].due_date == mocked_today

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

def test_sample_tasks_fixture(sample_tasks):
    """Test that the sample_tasks fixture works correctly."""
    assert len(sample_tasks) == 4
    assert sample_tasks[0].number == 1
    assert sample_tasks[3].is_completed == True
'''
    
    with open(test_path, 'w') as f:
        f.write(refactored_content)
    
    print(f"✅ Refactored {test_path}")

if __name__ == '__main__':
    print("🔧 Refactoring test suite...\n")
    
    # Create conftest.py
    create_conftest()
    
    # Refactor a test file as example
    refactor_test_file()
    
    print("\n🧪 Running refactored tests...")
    os.system('pytest tests/test_ghost_processor.py -xvs')
    
    print("\n✅ Test refactoring complete!")
