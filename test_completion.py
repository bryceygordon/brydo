#!/usr/bin/env python3
"""
Test script to debug completion archiving
"""

def test_completion():
    """Test if task completion and archiving works."""
    import os
    from otm.core import get_tasks, process_tasks
    from otm.config import Config
    
    todo_path = os.path.expanduser("~/todo.txt")
    done_path = os.path.expanduser("~/done.txt")
    
    print("=== BEFORE PROCESSING ===")
    print(f"Todo.txt exists: {os.path.exists(todo_path)}")
    print(f"Done.txt exists: {os.path.exists(done_path)}")
    
    if os.path.exists(todo_path):
        with open(todo_path, 'r') as f:
            content = f.read()
        print("\nTodo.txt content:")
        print(content[:500])  # First 500 chars
        
        # Check for completed tasks (x prefix)
        completed_lines = [line for line in content.split('\n') if line.strip().startswith('x ')]
        print(f"\nFound {len(completed_lines)} completed tasks:")
        for line in completed_lines:
            print(f"  - {line}")
    
    print("\n=== PROCESSING ===")
    try:
        process_tasks(todo_path)
        print("✅ Processing completed")
    except Exception as e:
        print(f"❌ Processing failed: {e}")
        return
    
    print("\n=== AFTER PROCESSING ===")
    print(f"Done.txt exists: {os.path.exists(done_path)}")
    
    if os.path.exists(done_path):
        with open(done_path, 'r') as f:
            done_content = f.read()
        print("\nDone.txt content:")
        print(done_content)
    else:
        print("❌ done.txt was not created")
        
        # Check config
        try:
            config = Config(todo_path)
            archive_path = config.defaults_config.get('archive_path')
            print(f"\nConfig archive_path: {archive_path}")
        except Exception as e:
            print(f"❌ Config error: {e}")

if __name__ == "__main__":
    test_completion()
