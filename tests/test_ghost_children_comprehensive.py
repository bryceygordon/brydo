#!/usr/bin/env python3
"""
test_ghost_children_comprehensive.py - Comprehensive tests for ghost children
"""
import pytest
from datetime import date, timedelta
from otm.core import process_tasks, get_tasks
from otm.processor import GhostCreationProcessor
from otm.task import Task

def test_ghost_processor_with_list_children(todo_file_factory, mocked_today):
    """Test that list-style children are properly handled."""
    content = """###---todo---###
Project review r:freq=weekly
    - Review code
    - Update docs
###---todo end---###"""
    
    todo_file = todo_file_factory(content)
    tasks = get_tasks(str(todo_file))
    
    # Find the project task
    project_tasks = [t for t in tasks if "Project review" in t.description]
    assert len(project_tasks) > 0, "Should have at least one Project review task"
    
    # Check if it's a ghost or spawned
    ghost_projects = [t for t in project_tasks if t.is_ghost]
    spawned_projects = [t for t in project_tasks if not t.is_ghost]
    
    # Should have at least the ghost
    assert len(ghost_projects) >= 1, "Should have ghost project"
    
    # Ghost should have children
    ghost = ghost_projects[0]
    assert len(ghost.children) == 2, f"Ghost should have 2 children, has {len(ghost.children)}"
    
    # If spawned (due today), check spawned version
    if spawned_projects:
        spawned = spawned_projects[0]
        assert len(spawned.children) == 2, f"Spawned should have 2 children, has {len(spawned.children)}"
        assert "Review code" in spawned.children[0].description
        assert "Update docs" in spawned.children[1].description

def test_direct_ghost_processor_children():
    """Test GhostCreationProcessor directly with children."""
    # Create parent with children
    parent = Task(
        raw_line="Weekly review r:freq=weekly",
        description="Weekly review",
        recurrence={"freq": "weekly"},
        is_ghost=False
    )
    
    child1 = Task(
        raw_line="    - Review PRs",
        description="Review PRs",
        parent=parent,
        indentation_level=1,
        is_ghost=False
    )
    
    child2 = Task(
        raw_line="    - Update tickets",  
        description="Update tickets",
        parent=parent,
        indentation_level=1,
        is_ghost=False
    )
    
    parent.children = [child1, child2]
    
    # Process with GhostCreationProcessor
    processor = GhostCreationProcessor()
    new_tasks = processor.process([parent, child1, child2])
    
    # Parent should be converted to ghost
    assert parent.is_ghost == True
    
    # Children should also be ghosts
    assert child1.is_ghost == True
    assert child2.is_ghost == True
    
    # If spawned, check spawned tasks
    if new_tasks:
        spawned_parent = new_tasks[0]
        assert len(spawned_parent.children) == 2
        assert not spawned_parent.is_ghost
        assert not spawned_parent.children[0].is_ghost

if __name__ == "__main__":
    pytest.main([__file__, "-xvs"])
