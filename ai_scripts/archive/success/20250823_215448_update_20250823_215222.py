#!/usr/bin/env python3
"""
Fix indentation issues in test_ghost_processor.py
"""
import os
import re

def fix_test_indentation():
    """Fix the indentation issues caused by removing pytest.raises blocks"""
    filepath = "tests/test_ghost_processor.py"
    
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Find the two broken test functions and fix them properly
    
    # Fix test_ghost_children_spawn_with_parent
    old_test1 = '''def test_ghost_children_spawn_with_parent(todo_file_factory, mocked_today):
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
        assert len(project.children) == 2'''

    new_test1 = '''def test_ghost_children_spawn_with_parent(todo_file_factory, mocked_today):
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
    assert len(project.children) == 2'''

    # Fix test_child_dates_adjust_relative_to_parent
    old_test2 = '''def test_child_dates_adjust_relative_to_parent(todo_file_factory, mocked_today):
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
        assert child2.due_date == date(2025, 8, 24)  # Parent + 2 days'''

    new_test2 = '''def test_child_dates_adjust_relative_to_parent(todo_file_factory, mocked_today):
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
    assert child2.due_date == date(2025, 8, 24)  # Parent + 2 days'''

    # Replace the broken functions
    content = content.replace(old_test1, new_test1)
    content = content.replace(old_test2, new_test2)
    
    with open(filepath, 'w') as f:
        f.write(content)
    
    print("✅ Fixed indentation in test_ghost_processor.py")

def main():
    fix_test_indentation()
    print("🎉 Indentation fixes applied!")

if __name__ == "__main__":
    main()
    
    # Verify syntax is now correct
    import subprocess
    result = subprocess.run(["python", "-m", "py_compile", "tests/test_ghost_processor.py"], 
                          capture_output=True, text=True)
    if result.returncode == 0:
        print("✅ Syntax is now correct")
        # Run the test
        os.system("pytest tests/test_ghost_processor.py::test_ghost_processor_moves_recurring_task_to_ghost -xvs")
    else:
        print("❌ Syntax errors remain:")
        print(result.stderr)
