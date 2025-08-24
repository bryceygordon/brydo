#!/usr/bin/env python3
"""
Debug the full integration flow to see where @@no tasks are getting lost
"""
import os

def debug_full_integration():
    """Debug the complete process_tasks -> get_tasks flow"""
    
    debug_script = '''
import sys
sys.path.insert(0, 'src')
import tempfile
from pathlib import Path

from otm.core import process_tasks, get_tasks

# Create a test file exactly like the failing test
with tempfile.TemporaryDirectory() as tmp_dir:
    todo_file = Path(tmp_dir) / "todo.txt"
    
    content = """###---todo---###
1 Keep this task
2 Don't want this @@no
3 Keep this too
###---todo end---###"""
    
    todo_file.write_text(content)
    
    print("=== BEFORE PROCESSING ===")
    tasks_before = get_tasks(str(todo_file))
    for i, task in enumerate(tasks_before):
        print(f"Task {i}: {task.description}")
        print(f"  Virtual tags: {task.virtual_tags}")
        print(f"  is_no_task: {getattr(task, 'is_no_task', 'NOT SET')}")
        print(f"  Number: {task.number}")
        print()
    
    print("=== PROCESSING ===")
    process_tasks(str(todo_file))
    
    print("=== AFTER PROCESSING ===")
    tasks_after = get_tasks(str(todo_file))
    for i, task in enumerate(tasks_after):
        print(f"Task {i}: {task.description}")
        print(f"  Virtual tags: {task.virtual_tags}")
        print(f"  is_no_task: {getattr(task, 'is_no_task', 'NOT SET')}")
        print(f"  Number: {task.number}")
        print()
    
    print("=== FILE CONTENT AFTER PROCESSING ===")
    final_content = todo_file.read_text()
    print(final_content)
    
    print("=== ANALYSIS ===")
    no_tasks = [t for t in tasks_after if "@@no" in t.virtual_tags]
    print(f"Tasks with @@no virtual tag: {len(no_tasks)}")
    
    if no_tasks:
        print("✅ Found @@no tasks!")
        for task in no_tasks:
            print(f"  - {task.description} (#{task.number})")
    else:
        print("❌ No @@no tasks found after processing")
        print("Tasks found:")
        for task in tasks_after:
            print(f"  - {task.description}: virtual_tags={task.virtual_tags}")
'''
    
    with open('debug_integration.py', 'w') as f:
        f.write(debug_script)
    
    print("🔍 Running full integration debug...")
    os.system('python debug_integration.py')
    os.remove('debug_integration.py')

def check_process_tasks_processor_order():
    """Make sure processors are running in the right order in process_tasks"""
    core_file = "src/otm/core.py"
    
    with open(core_file, 'r') as f:
        content = f.read()
    
    # Find the process_tasks function
    if 'def process_tasks(' in content:
        process_start = content.find('def process_tasks(')
        process_end = content.find('\ndef ', process_start + 1)
        if process_end == -1:
            process_end = len(content)
        
        process_section = content[process_start:process_end]
        
        print("🔍 Checking processor order in process_tasks:")
        
        # Check if StatusProcessor comes before NoTaskProcessor
        if 'StatusProcessor()' in process_section and 'NoTaskProcessor()' in process_section:
            status_pos = process_section.find('StatusProcessor()')
            no_pos = process_section.find('NoTaskProcessor()')
            
            if status_pos < no_pos:
                print("✅ StatusProcessor runs before NoTaskProcessor")
            else:
                print("❌ StatusProcessor runs AFTER NoTaskProcessor - this is wrong!")
                return False
        
        # Check if the processors are actually being run
        if 'for processor in processed_tasks:' in process_section:
            print("✅ Processor loop found")
        else:
            print("❌ No processor loop found!")
            return False
    
    return True

def fix_missing_config_reference():
    """Fix any missing config references in process_tasks"""
    core_file = "src/otm/core.py"
    
    with open(core_file, 'r') as f:
        content = f.read()
    
    # Check if process_tasks has config access
    if 'def process_tasks(' in content:
        process_start = content.find('def process_tasks(')
        process_end = content.find('\ndef ', process_start + 1)
        if process_end == -1:
            process_end = len(content)
        
        process_section = content[process_start:process_end]
        
        if 'config = Config(' not in process_section:
            # We need to add config loading to process_tasks
            old_line = 'processed_tasks = get_tasks(todo_filepath)'
            new_line = '''config = Config(filepath=todo_filepath)
    processed_tasks = get_tasks(todo_filepath)'''
            
            content = content.replace(old_line, new_line)
            print("✅ Added config loading to process_tasks")
            
            with open(core_file, 'w') as f:
                f.write(content)

def main():
    """Debug the full integration issue"""
    print("🔍 Debugging full integration...")
    
    debug_full_integration()
    
    print("\n🔍 Checking processor configuration...")
    if check_process_tasks_processor_order():
        print("✅ Processor order looks good")
    
    fix_missing_config_reference()
    
    print("🎉 Debug complete!")

if __name__ == "__main__":
    main()
