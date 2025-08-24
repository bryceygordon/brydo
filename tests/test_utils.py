"""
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
    
    # If description is overridden, also update raw_line to match
    if 'description' in overrides and 'raw_line' not in overrides:
        defaults['raw_line'] = overrides['description']
    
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
