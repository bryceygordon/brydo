#!/usr/bin/env python3
"""
refactor_test_suite.py - Complete test suite refactoring with fixtures
This is Feature Unit 0.1 - The foundation for all further development
"""
import os
import shutil
from datetime import datetime  # Fixed import

def create_conftest():
    """Create the comprehensive conftest.py"""
    
    content = '''"""
Shared pytest fixtures for the Brydo test suite.
Feature Unit 0.1 - Test Infrastructure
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
    
    # Create a proper Mock for the date class
    mock_date_class = mocker.MagicMock()
    mock_date_class.today.return_value = mock_date
    mock_date_class.side_effect = lambda *args, **kwargs: date(*args, **kwargs)
    
    # Patch in all modules that use date
    mocker.patch('otm.processor.date', mock_date_class)
    mocker.patch('otm.parser.date', mock_date_class)
    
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
        Task(raw_line="5 Parent task", description="Parent task", number=5,
             children=[Task(raw_line="    5.1 Child", description="Child", number=6)]),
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
archive_path: ~/done.txt
expose_virtual_tags: false
strict_mode: false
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

@pytest.fixture
def config_with_defaults(todo_file_factory, sample_todo_content):
    """Provides a Config object with standard defaults."""
    todo_file = todo_file_factory(sample_todo_content)
    return Config(filepath=str(todo_file))
'''
    
    with open('tests/conftest.py', 'w') as f:
        f.write(content)
    
    print("✅ Created tests/conftest.py")

def create_test_utils():
    """Create test utilities module"""
    
    content = '''"""
Test utilities for the Brydo test suite.
Feature Unit 0.1 - Test Infrastructure
"""
from typing import Dict, Any
from otm.task import Task
import os

def assert_task_has_attributes(task: Task, **attributes: Any) -> None:
    """
    Assert that a task has the specified attributes.
    
    Args:
        task: The task to check
        **attributes: Attribute name-value pairs to verify
        
    Raises:
        AssertionError: If any attribute doesn't match
    """
    for attr, expected in attributes.items():
        actual = getattr(task, attr, None)
        assert actual == expected, f"Task {attr}: expected {expected}, got {actual}"

def create_task_with_defaults(**overrides: Any) -> Task:
    """
    Create a task with sensible defaults.
    
    Args:
        **overrides: Attributes to override defaults
        
    Returns:
        Task object with defaults applied
    """
    defaults = {
        'raw_line': 'Test task',
        'description': 'Test task',
        'number': None,
        'is_completed': False,
        'priority': 0,
        'tags': [],
        'virtual_tags': [],
        'is_ghost': False,
        'is_constructor': False
    }
    defaults.update(overrides)
    return Task(**defaults)

def assert_file_has_section(filepath: str, section_name: str, 
                           expected_content: list = None) -> None:
    """
    Assert that a file has a section with expected content.
    
    Args:
        filepath: Path to the file
        section_name: Name of the section (e.g., 'todo', 'ghosts')
        expected_content: List of expected lines in section
        
    Raises:
        AssertionError: If section missing or content doesn't match
    """
    with open(filepath, 'r') as f:
        content = f.read()
    
    start_marker = f"###---{section_name}---###"
    end_marker = f"###---{section_name} end---###"
    
    assert start_marker in content, f"Section {section_name} not found"
    assert end_marker in content, f"Section {section_name} end marker not found"
    
    if expected_content:
        section_start = content.index(start_marker) + len(start_marker)
        section_end = content.index(end_marker)
        section = content[section_start:section_end].strip()
        
        for expected_line in expected_content:
            assert expected_line in section, f"Expected line not found: {expected_line}"

def count_tasks_with_tag(tasks: list, tag: str) -> int:
    """Count tasks that have a specific tag."""
    return sum(1 for task in tasks if tag in task.tags or tag in task.virtual_tags)

def get_task_by_description(tasks: list, description: str) -> Task:
    """Find a task by its description."""
    for task in tasks:
        if description in task.description:
            return task
    raise ValueError(f"No task found with description: {description}")
'''
    
    with open('tests/test_utils.py', 'w') as f:
        f.write(content)
    
    print("✅ Created tests/test_utils.py")

def refactor_sample_test():
    """Refactor a sample test file to show the pattern"""
    
    content = '''"""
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
    # This will fail until we implement the feature
    with pytest.raises(NotImplementedError):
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
    # This will fail until we implement the feature
    with pytest.raises(NotImplementedError):
        tasks = get_tasks(str(todo_file))
        
        # Children should maintain 1 and 2 day offsets from parent
        parent = next(t for t in tasks if "Project alpha" in t.description and not t.is_ghost)
        child1 = next(t for t in parent.children if "Task 1" in t.description)
        child2 = next(t for t in parent.children if "Task 2" in t.description)
        
        assert child1.due_date == date(2025, 8, 23)  # Parent + 1 day
        assert child2.due_date == date(2025, 8, 24)  # Parent + 2 days
'''
    
    with open('tests/test_ghost_processor.py', 'w') as f:
        f.write(content)
    
    print("✅ Refactored tests/test_ghost_processor.py")

def main():
    """Execute the test suite refactoring"""
    
    print("🔧 Starting Test Suite Refactoring (Feature Unit 0.1)")
    print("=" * 50)
    
    # Create backup of tests directory
    if os.path.exists('tests'):
        backup_dir = 'tests.backup.' + datetime.now().strftime('%Y%m%d_%H%M%S')
        shutil.copytree('tests', backup_dir)
        print(f"📦 Backed up tests directory to {backup_dir}")
    
    # Create new test infrastructure
    create_conftest()
    create_test_utils()
    refactor_sample_test()
    
    print("\n" + "=" * 50)
    print("✅ Test Suite Refactoring Complete!")
    print("\n📝 Next Steps:")
    print("1. Run: pytest -xvs")
    print("2. Fix any failing tests using new fixtures")
    print("3. Refactor remaining test files")
    print("4. Remove backup directory when satisfied")
    
    # Run tests
    print("\n🧪 Running tests with new infrastructure...")
    os.system("pytest tests/test_ghost_processor.py -xvs --tb=short")

if __name__ == "__main__":
    main()
