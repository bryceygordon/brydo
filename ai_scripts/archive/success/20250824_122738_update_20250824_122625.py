#!/usr/bin/env python3
"""
Very simple diagnostic to see what's actually happening
"""
import os
import shutil
from datetime import datetime

def main():
    """Simple diagnostic"""
    print("🔍 Simple diagnostic...")
    
    # Let's look at what the current process_tasks function actually looks like
    core_path = "src/otm/core.py"
    
    with open(core_path, 'r') as f:
        content = f.read()
    
    # Check what logic we actually have now
    if "_replace_section_in_content" in content:
        print("✅ New logic is present")
    else:
        print("❌ New logic is missing!")
    
    if "updated_content = _read_and_replace_section" in content:
        print("❌ Old broken logic is still present!")
    else:
        print("✅ Old logic removed")
    
    # Let's look at the entire process_tasks function
    print("\n🔍 Current process_tasks function:")
    
    # Find the process_tasks function
    start_pos = content.find("def process_tasks(")
    if start_pos == -1:
        print("❌ Can't find process_tasks function!")
        return
    
    # Find the end of the function (next def at same indentation or end of file)
    lines = content[start_pos:].split('\n')
    function_lines = []
    in_function = False
    
    for line in lines:
        if line.startswith('def process_tasks('):
            in_function = True
        elif in_function and line.startswith('def ') and not line.startswith('    '):
            break
        
        if in_function:
            function_lines.append(line)
    
    function_content = '\n'.join(function_lines[:50])  # First 50 lines
    print(function_content)
    
    # Let's also add a simple print to see if process_tasks is even called
    backup_path = f"{core_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(core_path, backup_path)
    
    # Add a simple debug print at the start of process_tasks
    old_start = '''def process_tasks(todo_filepath, backup=False, archive_path=None):
    if not acquire_lock(): 
        sys.exit(1)'''
    
    new_start = '''def process_tasks(todo_filepath, backup=False, archive_path=None):
    print(f"🚀 PROCESS_TASKS CALLED with file: {todo_filepath}")
    if not acquire_lock(): 
        sys.exit(1)'''
    
    content = content.replace(old_start, new_start)
    
    with open(core_path, 'w') as f:
        f.write(content)
    
    print("✅ Added debug print to process_tasks start")
    
    # Test it
    test_script = '''
import sys
sys.path.insert(0, "src")
from otm.core import process_tasks
from unittest.mock import patch
from datetime import date

print("=== SIMPLE TEST ===")

test_content = """###---todo---###
test task
###---todo end---###"""

with open("simple_diag.txt", "w") as f:
    f.write(test_content)

print("Before:")
print(open("simple_diag.txt").read())

mock_today = date(2025, 8, 20)
with patch('otm.parser.date') as mock_parser_date:
    with patch('otm.processor.date') as mock_processor_date:
        mock_parser_date.today.return_value = mock_today
        mock_processor_date.today.return_value = mock_today
        
        print("\\nCalling process_tasks...")
        process_tasks("simple_diag.txt")
        print("Done.")

print("\\nAfter:")
print(open("simple_diag.txt").read())
'''
    
    with open('simple_diag.py', 'w') as f:
        f.write(test_script)
    
    print("\n🧪 Running simple diagnostic...")
    os.system('python simple_diag.py')

if __name__ == "__main__":
    main()
