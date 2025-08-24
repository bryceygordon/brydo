#!/usr/bin/env python3
"""
Final debug to see what's happening with the processors
"""
import os

def final_debug_test():
    """Run the exact same test with detailed logging"""
    
    debug_script = '''
import sys
sys.path.insert(0, 'src')
import tempfile
from pathlib import Path

# Enable more detailed logging
import logging
logging.basicConfig(level=logging.DEBUG)

from otm.core import process_tasks, get_tasks

# Create the exact test case
with tempfile.TemporaryDirectory() as tmp_dir:
    todo_file = Path(tmp_dir) / "todo.txt"
    
    content = """###---todo---###
1 Keep this task
2 Don't want this @@no
3 Keep this too
###---todo end---###"""
    
    todo_file.write_text(content)
    
    print("=== DETAILED PROCESSING TRACE ===")
    process_tasks(str(todo_file))
    
    print("\\n=== FINAL RESULT ===")
    tasks = get_tasks(str(todo_file))
    
    print(f"Total tasks found: {len(tasks)}")
    for i, task in enumerate(tasks):
        print(f"Task {i+1}: '{task.description}'")
        print(f"  Virtual tags: {task.virtual_tags}")
        print(f"  has is_no_task: {hasattr(task, 'is_no_task')}")
        if hasattr(task, 'is_no_task'):
            print(f"  is_no_task value: {task.is_no_task}")
        print()
    
    # Check specifically for @@no
    no_tasks = [t for t in tasks if "@@no" in t.virtual_tags]
    print(f"Tasks with @@no virtual tag: {len(no_tasks)}")
    
    # Check file content
    print("\\n=== FILE CONTENT ===")
    final_content = todo_file.read_text()
    print(repr(final_content))
    
    if "###---no---###" in final_content:
        print("✅ No section was created!")
    else:
        print("❌ No section was NOT created")
'''
    
    with open('final_debug.py', 'w') as f:
        f.write(debug_script)
    
    print("🔍 Running final debug with detailed logging...")
    os.system('python final_debug.py')
    os.remove('final_debug.py')

def main():
    """Run final debug"""
    print("🔍 Final debugging attempt...")
    final_debug_test()

if __name__ == "__main__":
    main()
