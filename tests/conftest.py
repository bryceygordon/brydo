"""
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
