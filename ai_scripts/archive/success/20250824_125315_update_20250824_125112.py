#!/usr/bin/env python3
"""
Fix Section Management and File Writing Issues
Addresses the remaining section creation and writing problems
"""

import os
import shutil
import subprocess

def fix_read_and_replace_section():
    """Fix the _read_and_replace_section function to handle missing sections properly"""
    core_path = "src/otm/core.py"
    
    with open(core_path, 'r') as f:
        content = f.read()
    
    # Find and replace the _read_and_replace_section function
    old_function = '''def _read_and_replace_section(filepath: str, new_lines: List[str], section: str) -> List[str]:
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

    new_function = '''def _read_and_replace_section(filepath: str, new_lines: List[str], section: str) -> List[str]:
    """
    Read file and replace or create a specific section with new content.
    Returns the complete file content as a list of lines with newlines.
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            original_lines = f.readlines()
    except FileNotFoundError:
        original_lines = []

    start_marker = f"###---{section}---###\\n"
    end_marker = f"###---{section} end---###\\n"

    # Make sure new_lines have newlines
    new_lines_with_nl = []
    for line in new_lines:
        if line.endswith('\\n'):
            new_lines_with_nl.append(line)
        else:
            new_lines_with_nl.append(line + '\\n')

    # Find existing section boundaries
    start_index = -1
    end_index = -1
    
    for i, line in enumerate(original_lines):
        if line == start_marker:
            start_index = i
        elif line == end_marker and start_index >= 0:
            end_index = i
            break

    if start_index >= 0 and end_index >= 0:
        # Replace existing section
        lines_before = original_lines[:start_index + 1]
        lines_after = original_lines[end_index:]
        return lines_before + new_lines_with_nl + lines_after
    else:
        # Create new section at the end
        if original_lines and not original_lines[-1].endswith('\\n'):
            original_lines[-1] += '\\n'
        
        return original_lines + [start_marker] + new_lines_with_nl + [end_marker]'''

    content = content.replace(old_function, new_function)
    
    with open(core_path, 'w') as f:
        f.write(content)
    
    print("✅ Fixed _read_and_replace_section function")

def fix_process_tasks_section_writing():
    """Fix the process_tasks function to write sections correctly"""
    core_path = "src/otm/core.py"
    
    with open(core_path, 'r') as f:
        content = f.read()
    
    # Find the section writing part and replace it
    old_writing_logic = '''        # Write sections
        final_content = _read_and_replace_section(todo_filepath, composed_todo_lines, 'todo')
        
        # Always write ghosts section
        with open(todo_filepath, 'w') as f:
            f.writelines(final_content)
        final_content = _read_and_replace_section(todo_filepath, composed_ghost_lines, 'ghosts')
        
        # Only write no section if there are @@no tasks
        if no_tasks:
            with open(todo_filepath, 'w') as f:
                f.writelines(final_content)
            final_content = _read_and_replace_section(todo_filepath, composed_no_lines, 'no')
        
        # Final write
        with open(todo_filepath, 'w') as f:
            f.writelines(final_content)'''

    new_writing_logic = '''        # Write all sections in sequence
        # Start with todo section
        final_content = _read_and_replace_section(todo_filepath, composed_todo_lines, 'todo')
        
        # Add ghosts section
        final_content = _read_and_replace_section_in_memory(final_content, composed_ghost_lines, 'ghosts')
        
        # Add no section if there are @@no tasks
        if no_tasks:
            final_content = _read_and_replace_section_in_memory(final_content, composed_no_lines, 'no')
        
        # Write everything at once
        FileManager.atomic_write_raw(todo_filepath, final_content)'''

    content = content.replace(old_writing_logic, new_writing_logic)
    
    with open(core_path, 'w') as f:
        f.write(content)
    
    print("✅ Fixed process_tasks section writing logic")

def add_read_and_replace_section_in_memory():
    """Add a helper function to work with content in memory"""
    core_path = "src/otm/core.py"
    
    with open(core_path, 'r') as f:
        content = f.read()
    
    # Add the new function after the existing _read_and_replace_section function
    new_function = '''
def _read_and_replace_section_in_memory(file_lines: List[str], new_lines: List[str], section: str) -> List[str]:
    """
    Replace or create a specific section within existing file content in memory.
    Returns the complete file content as a list of lines with newlines.
    """
    start_marker = f"###---{section}---###\\n"
    end_marker = f"###---{section} end---###\\n"

    # Make sure new_lines have newlines
    new_lines_with_nl = []
    for line in new_lines:
        if line.endswith('\\n'):
            new_lines_with_nl.append(line)
        else:
            new_lines_with_nl.append(line + '\\n')

    # Find existing section boundaries
    start_index = -1
    end_index = -1
    
    for i, line in enumerate(file_lines):
        if line == start_marker:
            start_index = i
        elif line == end_marker and start_index >= 0:
            end_index = i
            break

    if start_index >= 0 and end_index >= 0:
        # Replace existing section
        lines_before = file_lines[:start_index + 1]
        lines_after = file_lines[end_index:]
        return lines_before + new_lines_with_nl + lines_after
    else:
        # Create new section at the end
        result = file_lines.copy()
        if result and not result[-1].endswith('\\n'):
            result[-1] += '\\n'
        
        return result + [start_marker] + new_lines_with_nl + [end_marker]
'''

    # Insert the new function right after the _read_and_replace_section function
    insertion_point = content.find("def get_tasks(todo_filepath: str")
    if insertion_point > 0:
        content = content[:insertion_point] + new_function + "\n" + content[insertion_point:]
    else:
        # Fallback: add at the end of imports section
        insertion_point = content.find("logger = logging.getLogger(__name__)")
        if insertion_point > 0:
            end_of_line = content.find('\n', insertion_point) + 1
            content = content[:end_of_line] + new_function + "\n" + content[end_of_line:]
    
    with open(core_path, 'w') as f:
        f.write(content)
    
    print("✅ Added _read_and_replace_section_in_memory function")

def verify_no_task_processor_working():
    """Run a quick test to see if @@no tasks are being identified correctly"""
    test_code = '''
import sys
sys.path.insert(0, "src")
from otm.parser import Parser
from otm.processor import StatusProcessor, NoTaskProcessor
from otm.task import Task

# Test @@no processing
raw_lines = ["1 Regular task", "2 Task I won't do @@no"]
parser = Parser()
tasks = parser.parse_lines(raw_lines)

# Run StatusProcessor to add virtual tags
status_processor = StatusProcessor()
status_processor.process(tasks)

# Check if @@no virtual tag was added
for task in tasks:
    print(f"Task: '{task.description}' - Virtual tags: {task.virtual_tags}")

# Run NoTaskProcessor
no_processor = NoTaskProcessor()
no_processor.process(tasks)

# Check if is_no_task was set
for task in tasks:
    is_no = getattr(task, 'is_no_task', False)
    print(f"Task: '{task.description}' - is_no_task: {is_no}")
'''
    
    with open("test_no_processor.py", "w") as f:
        f.write(test_code)
    
    print("\n🔍 Testing @@no task processing...")
    result = subprocess.run(["python", "test_no_processor.py"], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print("Errors:", result.stderr)
    
    # Clean up
    os.remove("test_no_processor.py")

def run_specific_tests():
    """Run the specific failing tests to check our progress"""
    print("\n🧪 Running specific failing tests...")
    
    tests = [
        "tests/test_segregation_archiving.py::TestNoTaskProcessor::test_no_tasks_move_to_no_section",
        "tests/test_segregation_archiving.py::TestSectionManagement::test_missing_sections_created_automatically",
    ]
    
    for test in tests:
        print(f"\n📋 Testing: {test}")
        result = subprocess.run(["pytest", test, "-xvs"], capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ {test.split('::')[-1]} PASSED")
        else:
            print(f"❌ {test.split('::')[-1]} FAILED")
            # Show the key error info
            lines = result.stdout.split('\n')
            for line in lines:
                if 'assert' in line or 'AssertionError' in line:
                    print(f"   Error: {line.strip()}")

def main():
    print("🔧 Fixing Section Management Issues")
    print("=" * 40)
    
    # Apply fixes
    fix_read_and_replace_section()
    add_read_and_replace_section_in_memory()
    fix_process_tasks_section_writing()
    
    # Test @@no processing in isolation
    verify_no_task_processor_working()
    
    # Run the failing tests
    run_specific_tests()
    
    print("\n✅ Section management fixes applied!")
    print("If tests are still failing, we may need to investigate the StatusProcessor")
    print("to ensure @@no virtual tags are being added correctly.")

if __name__ == "__main__":
    main()
