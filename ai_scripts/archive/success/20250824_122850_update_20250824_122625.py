#!/usr/bin/env python3
"""
Examine the complete process_tasks function and fix the actual issue
"""
import os
import shutil
from datetime import datetime

def main():
    """Fix the complete function"""
    print("🔧 Examining and fixing complete process_tasks function...")
    
    core_path = "src/otm/core.py"
    backup_path = f"{core_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(core_path, backup_path)
    
    with open(core_path, 'r') as f:
        content = f.read()
    
    # Let's find the complete process_tasks function
    start_pos = content.find("def process_tasks(")
    if start_pos == -1:
        print("❌ Can't find process_tasks function!")
        return
    
    # Find the end by looking for next function at same indentation level
    remaining = content[start_pos:]
    lines = remaining.split('\n')
    
    function_lines = []
    for i, line in enumerate(lines):
        if i == 0:  # First line (def process_tasks)
            function_lines.append(line)
        elif line.startswith('def ') and not line.startswith('    '):
            # Found next function at same level
            break
        else:
            function_lines.append(line)
    
    function_content = '\n'.join(function_lines)
    print("\n🔍 Complete process_tasks function:")
    print("="*80)
    print(function_content)
    print("="*80)
    
    # Now let's see if we can find where the file writing is actually happening
    if "FileManager.atomic_write_raw" in function_content:
        print("\n✅ Found FileManager.atomic_write_raw call")
        
        # Check what's being passed to it
        if "_replace_section_in_content" in function_content:
            print("✅ New section replacement function is being used")
        else:
            print("❌ New section replacement function is NOT being used")
            
    elif "_read_and_replace_section" in function_content:
        print("\n❌ Still using old _read_and_replace_section")
        print("🔧 Need to replace the entire file writing section")
        
    else:
        print("\n❌ No clear file writing logic found!")
    
    # Let's look for the specific problem area and replace it entirely
    # I'll search for the composer section and replace everything after it
    
    composer_section_start = function_content.find("# Compose lines for each section")
    if composer_section_start == -1:
        print("❌ Can't find composer section!")
        return
    
    # Find the end of the try block (before except)
    try_end = function_content.find("except Exception as e:")
    if try_end == -1:
        try_end = function_content.find("finally:")
        if try_end == -1:
            try_end = len(function_content) - 20  # Just before the end
    
    # Extract everything before the composer section
    function_start = function_content[:composer_section_start]
    
    # Extract everything after the file writing (exception handling, etc.)
    function_end = function_content[try_end:]
    
    # Create the new file writing section
    new_file_writing = '''# Compose lines for each section
        composed_todo_lines = composer.compose_lines(regular_tasks)
        composed_ghost_lines = composer.compose_lines(ghost_tasks)
        composed_no_lines = composer.compose_lines(no_tasks)
        
        print(f"🔧 DEBUG: Composed {len(composed_todo_lines)} todo lines")
        for i, line in enumerate(composed_todo_lines[:3]):  # Show first 3
            print(f"  {i}: '{line}'")
        
        # Read original file content
        try:
            with open(todo_filepath, 'r', encoding='utf-8') as f:
                original_content = f.read()
        except FileNotFoundError:
            original_content = ""
        
        # Replace all sections in the content
        final_content = _replace_section_in_content(original_content, composed_todo_lines, 'todo')
        final_content = _replace_section_in_content(final_content, composed_ghost_lines, 'ghosts')
        if no_tasks:
            final_content = _replace_section_in_content(final_content, composed_no_lines, 'no')
        
        # Write the final result
        with open(todo_filepath, 'w', encoding='utf-8') as f:
            f.write(final_content)
        
        print(f"🔧 DEBUG: Wrote final content to {todo_filepath}")

    '''
    
    # Reconstruct the complete function
    new_function = function_start + new_file_writing + function_end
    
    # Replace the old function with the new one
    new_content = content[:start_pos] + new_function + content[start_pos + len(function_content):]
    
    with open(core_path, 'w') as f:
        f.write(new_content)
    
    print("✅ Replaced complete process_tasks function with corrected file writing")
    
    # Test the fix
    test_script = '''
import sys
sys.path.insert(0, "src")
from otm.core import process_tasks
from unittest.mock import patch
from datetime import date

print("=== TESTING COMPLETE FIX ===")

test_content = """###---todo---###
test with priority p:2
simple task
###---todo end---###"""

with open("complete_test.txt", "w") as f:
    f.write(test_content)

print("Before:")
print(open("complete_test.txt").read())

mock_today = date(2025, 8, 20)
with patch('otm.parser.date') as mock_parser_date:
    with patch('otm.processor.date') as mock_processor_date:
        mock_parser_date.today.return_value = mock_today
        mock_processor_date.today.return_value = mock_today
        
        print("\\nCalling process_tasks...")
        process_tasks("complete_test.txt")
        print("Done.")

print("\\nAfter:")
result = open("complete_test.txt").read()
print(result)

# Check for success
if "1 test with priority p:2 c:2025-08-20" in result and "2 simple task c:2025-08-20" in result:
    print("\\n🎉 SUCCESS! Tasks properly processed!")
else:
    print("\\n❌ Still not working")
'''
    
    with open('complete_test.py', 'w') as f:
        f.write(test_script)
    
    print("\n🧪 Testing complete fix...")
    os.system('python complete_test.py')
    
    print("\n🏁 Running end-to-end test...")
    exit_code = os.system('pytest tests/test_end_to_end.py::test_full_process_run -xvs')
    
    if exit_code == 0:
        print("\n🎉 SUCCESS! End-to-end test finally passes!")
    else:
        print("\n⚠️ Still failing - will need to debug the _replace_section_in_content function")

if __name__ == "__main__":
    main()
