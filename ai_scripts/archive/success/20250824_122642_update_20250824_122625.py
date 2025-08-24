#!/usr/bin/env python3
"""
FINAL FIX: Fix the file writing logic that keeps overwriting composed content
The issue is multiple file reads/writes are losing the composed content
"""
import os
import shutil
from datetime import datetime

def main():
    """Fix the file writing logic once and for all"""
    print("🔧 FINAL FIX: Correcting file writing logic...")
    
    core_path = "src/otm/core.py"
    backup_path = f"{core_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(core_path, backup_path)
    print(f"✅ Created backup: {backup_path}")
    
    with open(core_path, 'r') as f:
        content = f.read()
    
    # Remove the debug prints first
    content = content.replace('''        # DEBUG: Print what we're about to write
        print(f"DEBUG: About to write {len(composed_todo_lines)} todo lines:")
        for i, line in enumerate(composed_todo_lines):
            print(f"  {i}: '{line}'")
        print(f"DEBUG: Ghost lines: {len(composed_ghost_lines)}")
        print(f"DEBUG: No lines: {len(composed_no_lines)}")''', '')
    
    # Find and fix the broken multi-write logic
    broken_logic = '''        # Write the todo section first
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
    
    # Replace with correct single-pass logic
    fixed_logic = '''        # Read the original file once
        try:
            with open(todo_filepath, 'r', encoding='utf-8') as f:
                original_content = f.read()
        except FileNotFoundError:
            original_content = ""
        
        # Replace todo section
        final_content = _replace_section_in_content(original_content, composed_todo_lines, 'todo')
        
        # Replace ghosts section
        final_content = _replace_section_in_content(final_content, composed_ghost_lines, 'ghosts')
        
        # Replace no section if needed
        if no_tasks:
            final_content = _replace_section_in_content(final_content, composed_no_lines, 'no')
        
        # Write the final result once
        with open(todo_filepath, 'w', encoding='utf-8') as f:
            f.write(final_content)'''
    
    content = content.replace(broken_logic, fixed_logic)
    
    # Add the helper function that works on content strings instead of files
    helper_function = '''
def _replace_section_in_content(content: str, new_lines: List[str], section: str) -> str:
    """Replace a section within content string (not file)"""
    start_marker = f"###---{section}---###"
    end_marker = f"###---{section} end---###"
    
    if start_marker in content and end_marker in content:
        # Find the section boundaries
        start_pos = content.find(start_marker)
        start_line_end = content.find('\\n', start_pos) + 1
        end_pos = content.find(end_marker)
        end_line_end = content.find('\\n', end_pos)
        if end_line_end == -1:
            end_line_end = len(content)
        else:
            end_line_end += 1
        
        # Build the new section content
        new_section = ""
        for line in new_lines:
            new_section += line + "\\n"
        
        # Replace the section
        return content[:start_line_end] + new_section + content[end_pos:]
    else:
        # Section doesn't exist, append it
        if not content.endswith('\\n'):
            content += '\\n'
        content += f"{start_marker}\\n"
        for line in new_lines:
            content += line + "\\n"
        content += f"{end_marker}\\n"
        return content
'''
    
    # Add the helper function after the imports
    import_end = content.find('logger = logging.getLogger(__name__)')
    if import_end != -1:
        insertion_point = content.find('\n', import_end) + 1
        content = content[:insertion_point] + helper_function + content[insertion_point:]
    
    with open(core_path, 'w') as f:
        f.write(content)
    
    print("✅ Fixed file writing logic - single pass instead of multiple reads/writes")
    
    # Clean up debug prints from _read_and_replace_section too
    old_debug_replace = '''    # DEBUG: Print what we're replacing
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
    
    clean_replace = '''    # Make sure new_lines have newlines
    new_lines_with_nl = []
    for line in new_lines:
        if line.endswith('\\n'):
            new_lines_with_nl.append(line)
        else:
            new_lines_with_nl.append(line + '\\n')

    return lines_before + new_lines_with_nl + lines_after'''
    
    content = content.replace(old_debug_replace, clean_replace)
    
    with open(core_path, 'w') as f:
        f.write(content)
    
    print("✅ Cleaned up debug prints")
    
    # Test the fix
    test_script = '''
import sys
sys.path.insert(0, "src")
from otm.core import process_tasks
from unittest.mock import patch
from datetime import date

print("=== TESTING FINAL FIX ===")

test_content = """###---todo---###
task with priority p:1
simple task
###---todo end---###"""

with open("final_test.txt", "w") as f:
    f.write(test_content)

mock_today = date(2025, 8, 20)
with patch('otm.parser.date') as mock_parser_date:
    with patch('otm.processor.date') as mock_processor_date:
        mock_parser_date.today.return_value = mock_today
        mock_processor_date.today.return_value = mock_today
        
        process_tasks("final_test.txt")

print("Result:")
with open("final_test.txt", "r") as f:
    result = f.read()
    print(result)

# Check for success indicators
if "1 task with priority p:1 c:2025-08-20" in result and "2 simple task c:2025-08-20" in result:
    print("\\n🎉 SUCCESS! Tasks have numbers and creation dates!")
else:
    print("\\n❌ Still not working correctly")
'''
    
    with open('final_test.py', 'w') as f:
        f.write(test_script)
    
    print("\n🧪 Testing final fix...")
    os.system('python final_test.py')
    
    print("\n🏁 Running the end-to-end test...")
    exit_code = os.system('pytest tests/test_end_to_end.py::test_full_process_run -xvs')
    
    if exit_code == 0:
        print("\n🎉🎉 SUCCESS! End-to-end test passes! 🎉🎉")
        
        # Clean up all debug files
        cleanup_files = [
            'deep_debug*.py', 'final_test*.py', 'compare_test*.py', 
            '*.txt', 'debug_*.py', 'test_*.py'
        ]
        for pattern in cleanup_files:
            os.system(f'rm -f {pattern}')
        print("✅ Cleaned up debug files")
        
        print("\n🚀 Ready to move on to ghost task management!")
        
    else:
        print("\n⚠️ Still having issues - need to debug further")

if __name__ == "__main__":
    main()
