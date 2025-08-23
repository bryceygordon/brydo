#!/usr/bin/env python3
"""
complete_ghost_management.py - Complete implementation of Ghost Task Management
Feature Unit 7.1 - Ghost Task Management System
"""
import os
import re
from datetime import date, timedelta

def update_processor():
    """Update processor.py with complete GhostCreationProcessor"""
    
    processor_file = 'src/otm/processor.py'
    
    # Read current content
    with open(processor_file, 'r') as f:
        content = f.read()
    
    # Check if GhostCreationProcessor exists and replace/add it
    if 'class GhostCreationProcessor' in content:
        # Find and replace the existing class
        pattern = r'class GhostCreationProcessor:.*?(?=\nclass |\Z)'
        replacement = '''class GhostCreationProcessor:
    """
    Converts regular tasks with recurrence rules into ghost tasks.
    Spawns immediate instances if due today or in the past.
    Handles parent-child relationships properly.
    """
    
    def process(self, tasks: List[Task]) -> List[Task]:
        """Process tasks to convert recurring ones to ghosts."""
        logger.info("Processing tasks for ghost creation...")
        new_tasks = []
        today = date.today()
        
        # Process in reverse to handle children before parents
        for task in reversed(tasks):
            # Skip if already a ghost, constructor, or has no recurrence
            if (task.is_ghost or 
                task.is_constructor or 
                not task.recurrence or
                (task.parent and task.parent.is_constructor)):
                continue
            
            # Convert to ghost
            logger.debug(f"Converting '{task.description}' to ghost task")
            task.is_ghost = True
            
            # Handle children - they become part of the ghost template
            if task.children:
                logger.debug(f"Task has {len(task.children)} children that will spawn with it")
                for child in task.children:
                    child.is_ghost = True
            
            # Calculate when the first occurrence should be
            next_date = self._calculate_next_date(task, today)
            task.next_recurrence_date = next_date
            
            # If it's due today or overdue, spawn immediately
            if next_date <= today:
                logger.debug(f"Spawning immediate instance of '{task.description}'")
                
                # Handle multiple overdue instances (max 3)
                spawn_count = 0
                current_date = next_date
                
                while current_date <= today and spawn_count < 3:
                    spawned = self._spawn_task_with_children(task, current_date)
                    new_tasks.append(spawned)
                    spawn_count += 1
                    
                    # Calculate next occurrence
                    current_date = self._calculate_next_date(task, current_date + timedelta(days=1))
                    if current_date == next_date:  # Prevent infinite loop
                        break
                
                # Update ghost's next recurrence
                task.next_recurrence_date = current_date
        
        return new_tasks
    
    def _calculate_next_date(self, task: Task, from_date: date) -> date:
        """Calculate the next occurrence date for a recurring task."""
        if not task.recurrence:
            return from_date
        
        # Reuse logic from RecurrenceProcessor
        rule_str = f"DTSTART:{from_date.strftime('%Y%m%d')}\\nRRULE:{';'.join([f'{k.upper()}={v}' for k, v in task.recurrence.items()])}"
        try:
            next_dt = rrulestr(rule_str, ignoretz=True).after(datetime.combine(from_date - timedelta(days=1), time(0, 0)))
            return next_dt.date() if next_dt else from_date
        except Exception:
            return from_date
    
    def _spawn_task_with_children(self, ghost: Task, spawn_date: date) -> Task:
        """Spawn a new task instance from a ghost, including children."""
        # Calculate date offset if ghost had original due date
        date_offset = timedelta(days=0)
        if ghost.due_date:
            date_offset = spawn_date - ghost.due_date
        
        # Spawn the parent task
        spawned = Task(
            raw_line=ghost.raw_line,
            description=ghost.description,
            priority=ghost.priority,
            tags=ghost.tags.copy(),
            due_date=spawn_date,
            creation_date=date.today(),
            is_ghost=False,
            indentation_level=ghost.indentation_level
        )
        
        # Spawn children with adjusted dates
        if ghost.children:
            spawned.children = []
            for ghost_child in ghost.children:
                child_due = None
                if ghost_child.due_date:
                    # Adjust child date relative to parent
                    child_due = ghost_child.due_date + date_offset
                
                spawned_child = Task(
                    raw_line=ghost_child.raw_line,
                    description=ghost_child.description,
                    priority=ghost_child.priority,
                    tags=ghost_child.tags.copy(),
                    due_date=child_due,
                    creation_date=date.today(),
                    is_ghost=False,
                    indentation_level=ghost_child.indentation_level,
                    parent=spawned
                )
                spawned.children.append(spawned_child)
        
        return spawned'''
        
        content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    else:
        # Add the class before the last class or at the end
        content += '\n\n' + replacement
    
    # Write back
    with open(processor_file, 'w') as f:
        f.write(content)
    
    print(f"✅ Updated {processor_file} with complete GhostCreationProcessor")

def update_core():
    """Update core.py to handle ghost section properly"""
    
    core_file = 'src/otm/core.py'
    
    with open(core_file, 'r') as f:
        content = f.read()
    
    # Find the process_tasks function and update it
    if 'def process_tasks' in content:
        # Replace the process_tasks function
        pattern = r'(def process_tasks\(todo_filepath, backup=False\):.*?)(finally:\s+release_lock\(\))'
        
        replacement = r'''\1    # Separate different types of tasks
        regular_tasks = [task for task in processed_tasks 
                        if not task.is_ghost and not task.is_constructor]
        ghost_tasks = [task for task in processed_tasks 
                      if task.is_ghost and not task.is_constructor]
        constructor_tasks = [task for task in processed_tasks 
                           if task.is_constructor]
        
        # Compose lines for each section
        composed_todo_lines = composer.compose_lines(regular_tasks)
        composed_ghost_lines = composer.compose_lines(ghost_tasks)
        
        # Update both sections
        final_content = _read_and_replace_section(todo_filepath, composed_todo_lines, 'todo')
        final_content = _read_and_replace_section(todo_filepath, composed_ghost_lines, 'ghosts')
        
        FileManager.atomic_write_raw(todo_filepath, final_content)

    except Exception as e:
        logger.error(f"An unexpected critical error occurred: {e}", exc_info=True)
        release_lock()
        sys.exit(1)
    \2'''
        
        content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    # Write back
    with open(core_file, 'w') as f:
        f.write(content)
    
    print(f"✅ Updated {core_file} to handle ghost section")

def update_parser():
    """Update parser to better handle parent-child relationships"""
    
    parser_file = 'src/otm/parser.py'
    
    with open(parser_file, 'r') as f:
        content = f.read()
    
    # Ensure the parser properly handles children for ghosts
    if 'def _parse_task_list' in content:
        # The parser already handles parent-child, but let's ensure ghost children work
        # Find the line where we parse ghosts
        pattern = r'(def _parse_task_list.*?is_ghost: bool\).*?)(return tasks)'
        
        replacement = r'''\1    # Add @@ghost virtual tag to all ghost section tasks
        if is_ghost:
            for task in tasks:
                if "@@ghost" not in task.virtual_tags:
                    task.virtual_tags.append("@@ghost")
        
        \2'''
        
        content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    # Write back
    with open(parser_file, 'w') as f:
        f.write(content)
    
    print(f"✅ Updated {parser_file} to add @@ghost virtual tag")

def create_integration_test():
    """Create a comprehensive integration test"""
    
    test_content = '''#!/usr/bin/env python3
"""
test_ghost_integration.py - Integration tests for complete ghost management
"""
import pytest
from datetime import date, timedelta
from otm.core import process_tasks, get_tasks
from tests.test_utils import assert_file_has_section

def test_full_ghost_workflow(tmp_path, mocked_today):
    """Test the complete ghost task workflow."""
    
    # Create a todo file with various recurring tasks
    todo_content = """###---todo---###
Daily standup r:freq=daily
Weekly project review r:freq=weekly d:2025-08-20
    - Review PRs
    - Update documentation
Monthly report r:freq=monthly d:2025-08-01
Regular task without recurrence
###---todo end---###
###---ghosts---###
###---ghosts end---###"""
    
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text(todo_content)
    
    # Process the file
    process_tasks(str(todo_file))
    
    # Read back and verify
    processed_content = todo_file.read_text()
    
    # Check that ghosts section has the recurring tasks
    assert "###---ghosts---###" in processed_content
    assert "Daily standup" in processed_content
    assert "Weekly project review" in processed_content
    
    # Check that todo section has spawned instances
    tasks = get_tasks(str(todo_file))
    
    # Should have regular task + spawned instances
    regular_tasks = [t for t in tasks if not t.is_ghost]
    ghost_tasks = [t for t in tasks if t.is_ghost]
    
    # Verify ghost tasks exist
    assert len(ghost_tasks) >= 3  # Daily, Weekly, Monthly
    
    # Verify spawned tasks exist (at least daily should spawn)
    daily_spawned = [t for t in regular_tasks if "Daily standup" in t.description]
    assert len(daily_spawned) >= 1
    
    # Verify project with children
    project_ghosts = [t for t in ghost_tasks if "Weekly project review" in t.description]
    assert len(project_ghosts) == 1
    assert len(project_ghosts[0].children) == 2

def test_child_date_adjustment(tmp_path, mocked_today):
    """Test that child dates adjust relative to parent."""
    
    todo_content = """###---todo---###
Project alpha r:freq=weekly d:2025-08-15
    Task 1 d:2025-08-16
    Task 2 d:2025-08-17
###---todo end---###"""
    
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text(todo_content)
    
    # Process (should spawn because 2025-08-15 < 2025-08-22)
    process_tasks(str(todo_file))
    
    tasks = get_tasks(str(todo_file))
    
    # Find the spawned project
    spawned_projects = [t for t in tasks if "Project alpha" in t.description and not t.is_ghost]
    assert len(spawned_projects) >= 1
    
    project = spawned_projects[0]
    assert len(project.children) == 2
    
    # Children should have dates 1 and 2 days after the new spawn date
    spawn_date = project.due_date
    child1 = next(c for c in project.children if "Task 1" in c.description)
    child2 = next(c for c in project.children if "Task 2" in c.description)
    
    assert child1.due_date == spawn_date + timedelta(days=1)
    assert child2.due_date == spawn_date + timedelta(days=2)

if __name__ == "__main__":
    pytest.main([__file__, "-xvs"])
'''
    
    with open('tests/test_ghost_integration.py', 'w') as f:
        f.write(test_content)
    
    print("✅ Created tests/test_ghost_integration.py")

def main():
    """Execute the ghost management completion"""
    
    print("🔧 Completing Ghost Task Management (Feature Unit 7.1)")
    print("=" * 50)
    
    # Update all necessary files
    update_processor()
    update_core()
    update_parser()
    create_integration_test()
    
    print("\n" + "=" * 50)
    print("✅ Ghost Management Implementation Complete!")
    print("\n📝 Testing the implementation...")
    
    # Run the tests
    os.system("pytest tests/test_ghost_processor.py -xvs --tb=short")
    
    print("\n🧪 Running integration tests...")
    os.system("pytest tests/test_ghost_integration.py -xvs --tb=short")
    
    print("\n📋 Next Steps:")
    print("1. Review any failing tests")
    print("2. Test with real todo.txt files")
    print("3. Update DOCS.md with ghost task documentation")
    print("4. Commit using ./commit.py")

if __name__ == "__main__":
    main()
