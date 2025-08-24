#!/usr/bin/env python3
"""
Deep debug to find exactly where the composed lines are being lost
"""
import os
import shutil
from datetime import datetime

def main():
    """Deep debug the processing pipeline"""
    print("🔍 Deep debugging the processing pipeline...")
    
    # Let's add debug prints to the core.py file to trace execution
    core_path = "src/otm/core.py"
    backup_path = f"{core_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(core_path, backup_path)
    
    with open(core_path, 'r') as f:
        content = f.read()
    
    # Add debug prints to trace what's happening
    old_compose_section = '''        # Compose lines for each section
        composed_todo_lines = composer.compose_lines(regular_tasks)
        composed_ghost_lines = composer.compose_lines(ghost_tasks)
        composed_no_lines = composer.compose_lines(no_tasks)'''
    
    new_compose_section = '''        # Compose lines for each section
        composed_todo_lines = composer.compose_lines(regular_tasks)
        composed_ghost_lines = composer.compose_lines(ghost_tasks)
        composed_no_lines = composer.compose_lines(no_tasks)
        
        # DEBUG: Print what we're about to write
        print(f"DEBUG: About to write {len(composed_todo_lines)} todo lines:")
        for i, line in enumerate(composed_todo_lines):
            print(f"  {i}: '{line}'")
        print(f"DEBUG: Ghost lines: {len(composed_ghost_lines)}")
        print(f"DEBUG: No lines: {len(composed_no_lines)}")'''
    
    content = content.replace(old_compose_section, new_compose_section)
    
    # Also add debug to the _read_and_replace_section function
    old_read_replace = '''    lines_before = original_lines[:start_index + 1]
    lines_after = original_lines[end_index:]
    
    # Make sure new_lines have newlines
    new_lines_with_nl = []
    for line in new_lines:
        if line.endswith('\\n'):
            new_lines_with_nl.append(line)
        else:
            new_lines_with_nl.append(line + '\\n')

    return lines_before + new_lines_with_nl + lines_after'''
    
    new_read_replace = '''    lines_before = original_lines[:start_index + 1]
    lines_after = original_lines[end_index:]
    
    # DEBUG: Print what we're replacing
    print(f"DEBUG: Replacing section '{section}' with {len(new_lines)} lines:")
    for i, line in enumerate(new_lines):
        print(f"  {i}: '{line[:50]}...' " if len(line) > 50 else f"  {i}: '{line}'")
    
    # Make sure new_lines have newlines
    new_lines_with_nl = []
    for line in new_lines:
        if line.endswith('\\n'):
            new_lines_with_nl.append(line)
        else:
            new_lines_with_nl.append(line + '\\n')

    result = lines_before + new_lines_with_nl + lines_after
    print(f"DEBUG: Result has {len(result)} total lines")
    return result'''
    
    content = content.replace(old_read_replace, new_read_replace)
    
    with open(core_path, 'w') as f:
        f.write(content)
    
    print("✅ Added debug prints to core.py")
    
    # Now let's test a simple case to see the debug output
    test_script = '''
import sys
sys.path.insert(0, "src")
from otm.core import process_tasks
from unittest.mock import patch
from datetime import date

print("=== DEEP DEBUG TEST ===")

test_content = """###---todo---###
simple task
###---todo end---###"""

with open("deep_debug.txt", "w") as f:
    f.write(test_content)

mock_today = date(2025, 8, 20)
with patch('otm.parser.date') as mock_parser_date:
    with patch('otm.processor.date') as mock_processor_date:
        mock_parser_date.today.return_value = mock_today
        mock_processor_date.today.return_value = mock_today
        
        print("\\n--- CALLING PROCESS_TASKS ---")
        process_tasks("deep_debug.txt")
        print("--- PROCESS_TASKS COMPLETE ---\\n")

print("Final result:")
with open("deep_debug.txt", "r") as f:
    print(f.read())
'''
    
    with open('deep_debug_test.py', 'w') as f:
        f.write(test_script)
    
    print("\n🧪 Running deep debug test...")
    os.system('python deep_debug_test.py')
    
    # Let's also check if the issue is that the processing is NOT happening during process_tasks
    # but only during get_tasks. Let's verify by checking what get_tasks returns vs process_tasks
    
    compare_script = '''
import sys
sys.path.insert(0, "src")
from otm.core import process_tasks, get_tasks
from unittest.mock import patch
from datetime import date

print("=== COMPARING GET_TASKS VS PROCESS_TASKS ===")

test_content = """###---todo---###
task with priority p:1
###---todo end---###"""

with open("compare_test.txt", "w") as f:
    f.write(test_content)

mock_today = date(2025, 8, 20)
with patch('otm.parser.date') as mock_parser_date:
    with patch('otm.processor.date') as mock_processor_date:
        mock_parser_date.today.return_value = mock_today
        mock_processor_date.today.return_value = mock_today
        
        print("\\n--- GET_TASKS RESULT ---")
        tasks = get_tasks("compare_test.txt")
        for task in tasks:
            print(f"Task: number={task.number}, desc='{task.description}', priority={task.priority}, created={task.creation_date}")
        
        print("\\n--- PROCESS_TASKS CALL ---")
        process_tasks("compare_test.txt")
        
        print("\\n--- FILE AFTER PROCESS_TASKS ---")
        with open("compare_test.txt", "r") as f:
            print(f.read())
'''
    
    with open('compare_test.py', 'w') as f:
        f.write(compare_script)
    
    print("\n🔍 Comparing get_tasks vs process_tasks...")
    os.system('python compare_test.py')

if __name__ == "__main__":
    main()
