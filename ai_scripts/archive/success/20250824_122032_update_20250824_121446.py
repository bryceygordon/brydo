#!/usr/bin/env python3
"""
Debug and fix the composer/processing pipeline issue.
The tasks are missing numbers and creation dates in final output.
"""
import os
import shutil
from datetime import datetime

def main():
    """Debug and fix the processing pipeline"""
    print("🔧 Debugging processing pipeline...")
    
    # Let's look at what process_tasks() is actually doing
    core_path = "src/otm/core.py"
    
    with open(core_path, 'r') as f:
        core_content = f.read()
    
    # Check if process_tasks() is actually calling the composer
    if "compose_lines" in core_content and "Composer()" in core_content:
        print("✅ process_tasks() calls the composer")
    else:
        print("❌ process_tasks() might not be calling the composer properly")
    
    # Let's create a simple test to trace exactly what's happening
    trace_script = '''
import sys
sys.path.insert(0, "src")
from otm.core import process_tasks
from unittest.mock import patch
from datetime import date

print("=== TRACING PROCESS_TASKS ===")

# Create minimal test file
test_content = """###---todo---###
task with priority p:1
###---todo end---###"""

with open("trace_test.txt", "w") as f:
    f.write(test_content)

print("File before processing:")
with open("trace_test.txt", "r") as f:
    print(f.read())

# Mock dates and process
mock_today = date(2025, 8, 20)
with patch('otm.parser.date') as mock_parser_date:
    with patch('otm.processor.date') as mock_processor_date:
        mock_parser_date.today.return_value = mock_today
        mock_processor_date.today.return_value = mock_today
        
        print("\\nCalling process_tasks...")
        process_tasks("trace_test.txt")

print("\\nFile after processing:")
with open("trace_test.txt", "r") as f:
    final = f.read()
    print(f"'{final}'")
    
# Check specifically what's in the todo section
lines = final.split("\\n")
todo_lines = []
in_todo = False
for line in lines:
    if line == "###---todo---###":
        in_todo = True
        continue
    elif line == "###---todo end---###":
        break
    elif in_todo and line.strip():
        todo_lines.append(line)

print(f"\\nTodo section contains {len(todo_lines)} lines:")
for line in todo_lines:
    print(f"  '{line}'")

# This should help us see exactly what's being written
'''
    
    with open('trace_processing.py', 'w') as f:
        f.write(trace_script)
    
    print("🔍 Tracing what process_tasks actually does...")
    os.system('python trace_processing.py')
    
    # Also let's look at the exact end-to-end test content
    test_path = "tests/test_end_to_end.py"
    with open(test_path, 'r') as f:
        test_content = f.read()
    
    # Check if the test is reading the file correctly
    print("\n🔍 Checking how the test reads final content...")
    
    if "task_lines_only" in test_content:
        print("✅ Test filters out section markers")
        
        # Let's create the exact same test logic to see what it gets
        exact_test = '''
import sys
sys.path.insert(0, "src") 
from otm.core import process_tasks
from unittest.mock import patch
from datetime import date

# Recreate the EXACT test scenario
todo_filepath = "exact_test.txt"
initial_content = [
    "###---todo---###",
    "task with priority p:1", 
    "a simple task with no attributes",
    "task with a due date d:2025-08-25",
    "a higher priority task p:5",
    "###---todo end---###"
]

with open(todo_filepath, "w") as f:
    f.write("\\n".join(initial_content))

print("Initial content:")
print("\\n".join(initial_content))

mock_today = date(2025, 8, 20)
with patch('otm.parser.date') as mocked_parser_date:
    with patch('otm.processor.date') as mocked_processor_date:
        mocked_parser_date.today.return_value = mock_today
        mocked_processor_date.today.return_value = mock_today
        
        process_tasks(todo_filepath=todo_filepath)

final_content_lines = open(todo_filepath).read().strip().split('\\n')

print("\\nFinal content:")
for i, line in enumerate(final_content_lines):
    print(f"{i}: '{line}'")

# Filter exactly like the test
task_lines_only = [
    line for line in final_content_lines
    if (line.strip() and 
        not line.startswith("###---") and
        not line.endswith("---###"))
]

print(f"\\nFiltered task lines ({len(task_lines_only)}):")
for line in task_lines_only:
    print(f"  '{line}'")

print("\\nExpected:")
expected_content = [
    "4 a higher priority task p:5 c:2025-08-20",
    "1 task with priority p:1 c:2025-08-20", 
    "3 task with a due date c:2025-08-20 d:2025-08-25",
    "2 a simple task with no attributes c:2025-08-20",
]
for line in expected_content:
    print(f"  '{line}'")
'''
        
        with open('exact_test_recreation.py', 'w') as f:
            f.write(exact_test)
        
        print("🔍 Running exact test recreation...")
        os.system('python exact_test_recreation.py')

if __name__ == "__main__":
    main()
