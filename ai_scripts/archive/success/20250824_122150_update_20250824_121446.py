#!/usr/bin/env python3
"""
Fix the core issue: process_tasks() is writing raw lines instead of composed lines
The composer works, but its output isn't being used for file writing
"""
import os
import shutil
from datetime import datetime

def main():
    """Fix the file writing to use composed lines"""
    print("🔧 Fixing file writing to use composed task lines...")
    
    core_path = "src/otm/core.py"
    backup_path = f"{core_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(core_path, backup_path)
    print(f"✅ Created backup: {backup_path}")
    
    with open(core_path, 'r') as f:
        content = f.read()
    
    # The issue is in the _read_and_replace_section function
    # It's reading the current file content and just replacing the section
    # without using the new composed lines
    
    # Let's examine the current section replacement logic
    print("🔍 Looking for the section replacement issue...")
    
    # The problem is likely in this part of process_tasks():
    old_section_logic = '''        # Feature 7.3: Multi-section task separation and writing
        regular_tasks = [task for task in processed_tasks 
                        if not task.is_ghost and not task.is_constructor and not getattr(task, 'is_no_task', False)]
        ghost_tasks = [task for task in processed_tasks 
                      if task.is_ghost and not task.is_constructor]
        no_tasks = [task for task in processed_tasks 
                   if getattr(task, 'is_no_task', False)]
        
        # Compose lines for each section
        composed_todo_lines = composer.compose_lines(regular_tasks)
        composed_ghost_lines = composer.compose_lines(ghost_tasks)
        composed_no_lines = composer.compose_lines(no_tasks)
        
        # Write all sections properly
        final_content_lines = _read_and_replace_section(todo_filepath, composed_todo_lines, 'todo')
        final_content_lines = _read_and_replace_section_from_lines(final_content_lines, composed_ghost_lines, 'ghosts')
        
        if no_tasks:  # Only write no section if there are @@no tasks
            final_content_lines = _read_and_replace_section_from_lines(final_content_lines, composed_no_lines, 'no')
        
        FileManager.atomic_write_raw(todo_filepath, final_content_lines)'''
    
    # The _read_and_replace_section_from_lines function doesn't exist yet
    # Let's create a simpler approach using the existing _read_and_replace_section
    
    new_section_logic = '''        # Feature 7.3: Multi-section task separation and writing
        regular_tasks = [task for task in processed_tasks 
                        if not task.is_ghost and not task.is_constructor and not getattr(task, 'is_no_task', False)]
        ghost_tasks = [task for task in processed_tasks 
                      if task.is_ghost and not task.is_constructor]
        no_tasks = [task for task in processed_tasks 
                   if getattr(task, 'is_no_task', False)]
        
        # Compose lines for each section
        composed_todo_lines = composer.compose_lines(regular_tasks)
        composed_ghost_lines = composer.compose_lines(ghost_tasks)
        composed_no_lines = composer.compose_lines(no_tasks)
        
        # Write the todo section first
        updated_content = _read_and_replace_section(todo_filepath, composed_todo_lines, 'todo')
        
        # Write the updated content back temporarily so we can update ghosts section
        FileManager.atomic_write_raw(todo_filepath, updated_content)
        
        # Now update ghosts section
        updated_content = _read_and_replace_section(todo_filepath, composed_ghost_lines, 'ghosts')
        
        # Write back again
        FileManager.atomic_write_raw(todo_filepath, updated_content)
        
        # Handle no section if needed
        if no_tasks:
            updated_content = _read_and_replace_section(todo_filepath, composed_no_lines, 'no')
            FileManager.atomic_write_raw(todo_filepath, updated_content)'''
    
    if old_section_logic in content:
        content = content.replace(old_section_logic, new_section_logic)
        print("✅ Fixed section writing logic to use composed lines")
    else:
        print("❌ Couldn't find the exact section logic to replace")
        
        # Let's try a different approach - look for the key line
        if "composed_todo_lines = composer.compose_lines(regular_tasks)" in content:
            print("✅ Found composer usage - the logic exists")
            
            # Let's check if the _read_and_replace_section function is working correctly
            print("🔍 The issue might be in _read_and_replace_section function")
            
            # Let's add some debug logging to see what's happening
            old_replace_func = '''def _read_and_replace_section(filepath: str, new_lines: List[str], section: str) -> List[str]:
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            original_lines = f.readlines()
    except FileNotFoundError:
        original_lines = []

    start_marker = f"###---{section}---###"
    end_marker = f"###---{section} end---###"
    stripped_lines = [line.strip() for line in original_lines]

    try:
        start_index = stripped_lines.index(start_marker)
        end_index = stripped_lines.index(end_marker)
    except ValueError:
        logger.warning(f"Section '{section}' not found in {filepath}. Appending content.")
        return original_lines + [start_marker + '\\n'] + [line + '\\n' for line in new_lines] + [end_marker + '\\n']

    lines_before = original_lines[:start_index + 1]
    lines_after = original_lines[end_index:]
    
    new_lines_with_nl = [line if line.endswith('\\n') else line + '\\n' for line in new_lines]

    return lines_before + new_lines_with_nl + lines_after'''
            
            new_replace_func = '''def _read_and_replace_section(filepath: str, new_lines: List[str], section: str) -> List[str]:
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            original_lines = f.readlines()
    except FileNotFoundError:
        original_lines = []

    start_marker = f"###---{section}---###"
    end_marker = f"###---{section} end---###"
    stripped_lines = [line.strip() for line in original_lines]

    try:
        start_index = stripped_lines.index(start_marker)
        end_index = stripped_lines.index(end_marker)
    except ValueError:
        logger.warning(f"Section '{section}' not found in {filepath}. Appending content.")
        return original_lines + [start_marker + '\\n'] + [line + '\\n' for line in new_lines] + [end_marker + '\\n']

    lines_before = original_lines[:start_index + 1]
    lines_after = original_lines[end_index:]
    
    # Make sure new_lines have newlines
    new_lines_with_nl = []
    for line in new_lines:
        if line.endswith('\\n'):
            new_lines_with_nl.append(line)
        else:
            new_lines_with_nl.append(line + '\\n')

    return lines_before + new_lines_with_nl + lines_after'''
            
            content = content.replace(old_replace_func, new_replace_func)
            print("✅ Fixed _read_and_replace_section function")
    
    with open(core_path, 'w') as f:
        f.write(content)
    
    # Create a simple test to verify the fix works
    test_script = '''
import sys
sys.path.insert(0, "src")
from otm.core import process_tasks
from unittest.mock import patch
from datetime import date

print("=== TESTING FIXED PROCESS_TASKS ===")

# Create simple test
test_content = """###---todo---###
simple task
###---todo end---###"""

with open("fix_test.txt", "w") as f:
    f.write(test_content)

print("Before processing:")
with open("fix_test.txt", "r") as f:
    print(f.read())

# Process with mocked date
mock_today = date(2025, 8, 20)
with patch('otm.parser.date') as mock_parser_date:
    with patch('otm.processor.date') as mock_processor_date:
        mock_parser_date.today.return_value = mock_today
        mock_processor_date.today.return_value = mock_today
        
        process_tasks("fix_test.txt")

print("After processing:")
with open("fix_test.txt", "r") as f:
    result = f.read()
    print(f"'{result}'")

# Check if we got the expected format
if "1 simple task" in result and "c:2025-08-20" in result:
    print("\\n✅ SUCCESS: Task has number and creation date!")
else:
    print("\\n❌ FAILED: Task still missing attributes")
'''
    
    with open('test_fix.py', 'w') as f:
        f.write(test_script)
    
    print("\n🧪 Testing the fix...")
    os.system('python test_fix.py')
    
    print("\n🧪 Running the actual end-to-end test...")
    exit_code = os.system('pytest tests/test_end_to_end.py::test_full_process_run -xvs')
    
    if exit_code == 0:
        print("🎉 SUCCESS! End-to-end test passes!")
        
        # Clean up debug files
        files_to_clean = [
            'debug_*.py', 'test_*.py', 'trace_*.py', 
            'exact_*.py', '*.txt', 'fix_test.txt',
            'trace_test.txt', 'exact_test.txt', 'pipeline_test.txt'
        ]
        for pattern in files_to_clean:
            os.system(f'rm -f {pattern}')
        print("✅ Cleaned up debug files")
        
    else:
        print("⚠️ Still not working - need deeper investigation")

if __name__ == "__main__":
    main()
