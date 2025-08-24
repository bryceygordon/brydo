#!/usr/bin/env python3
"""
Fix the core issues preventing task processing:
1. Tasks missing numbers (NumberingProcessor not running)
2. Tasks missing creation dates (Date mocking or parser issue)
3. Processor chain execution problems
"""
import os
import shutil
from datetime import datetime

def main():
    """Fix the core task processing issues"""
    print("🔧 Fixing task processing issues...")
    
    # Issue 1: Fix the test mocking - it's only mocking parser.date, not processor.date
    test_path = "tests/test_end_to_end.py"
    test_backup = f"{test_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(test_path, test_backup)
    
    with open(test_path, 'r') as f:
        test_content = f.read()
    
    # Fix the mocking - need to mock both parser and processor dates
    old_mocking = """    # ROBUST MOCKING PATTERN
    mock_today = date(2025, 8, 20)
    mocked_date = mocker.patch('otm.parser.date')
    mocked_date.today.return_value = mock_today"""
    
    new_mocking = """    # ROBUST MOCKING PATTERN
    mock_today = date(2025, 8, 20)
    mocked_parser_date = mocker.patch('otm.parser.date')
    mocked_parser_date.today.return_value = mock_today
    mocked_processor_date = mocker.patch('otm.processor.date')
    mocked_processor_date.today.return_value = mock_today"""
    
    test_content = test_content.replace(old_mocking, new_mocking)
    
    with open(test_path, 'w') as f:
        f.write(test_content)
    print("✅ Fixed test mocking to include processor.date")
    
    # Issue 2: Fix the duplicate processor call in get_tasks
    core_path = "src/otm/core.py"
    core_backup = f"{core_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(core_path, core_backup)
    
    with open(core_path, 'r') as f:
        content = f.read()
    
    # Remove the duplicate processor.process call
    old_duplicate = """    for processor in processors:
        if isinstance(processor, (RecurrenceProcessor, GhostCreationProcessor)):
            newly_spawned = processor.process(processed_tasks)
            processed_tasks.extend(newly_spawned)
            processed_tasks = processor.process(processed_tasks)
        else:
            processor.process(processed_tasks)"""
    
    new_fixed = """    for processor in processors:
        if isinstance(processor, (RecurrenceProcessor, GhostCreationProcessor)):
            newly_spawned = processor.process(processed_tasks)
            processed_tasks.extend(newly_spawned)
        else:
            processor.process(processed_tasks)"""
    
    content = content.replace(old_duplicate, new_fixed)
    
    with open(core_path, 'w') as f:
        f.write(content)
    print("✅ Fixed duplicate processor call in get_tasks")
    
    # Issue 3: Ensure NumberingProcessor is working
    processor_path = "src/otm/processor.py"
    with open(processor_path, 'r') as f:
        processor_content = f.read()
    
    # Check if NumberingProcessor has the right logic
    if "NumberingProcessor" in processor_content:
        print("✅ NumberingProcessor exists")
        
        # Check if it's filtering correctly
        numbering_check = "not task.is_ghost and not task.is_constructor"
        if numbering_check in processor_content:
            print("✅ NumberingProcessor has correct filtering logic")
        else:
            print("⚠️  NumberingProcessor might have filtering issues")
    
    print("\n🧪 Testing the fixes...")
    
    # Test 1: Basic parser test
    print("Testing parser...")
    os.system('pytest tests/test_parser.py::test_parser_handles_basic_tasks -v')
    
    # Test 2: End-to-end with better mocking
    print("\nTesting end-to-end with improved mocking...")
    exit_code = os.system('pytest tests/test_end_to_end.py::test_full_process_run -xvs')
    
    if exit_code == 0:
        print("✅ End-to-end test passes!")
    else:
        print("⚠️  Still failing - let's debug task processing step by step")
        
        # Debug: Let's create a simple debug script
        debug_script = '''
import sys
sys.path.insert(0, "src")
from otm.core import get_tasks
from otm.config import Config
from unittest.mock import patch
from datetime import date

# Create a simple test file
with open("debug_todo.txt", "w") as f:
    f.write("""###---todo---###
task with priority p:1
a simple task with no attributes
###---todo end---###""")

print("Testing task processing...")

# Mock the date
mock_today = date(2025, 8, 20)
with patch('otm.parser.date') as mock_parser_date:
    with patch('otm.processor.date') as mock_processor_date:
        mock_parser_date.today.return_value = mock_today
        mock_processor_date.today.return_value = mock_today
        
        tasks = get_tasks("debug_todo.txt")
        
        print(f"Got {len(tasks)} tasks:")
        for task in tasks:
            print(f"  - Number: {task.number}")
            print(f"  - Description: {task.description}")  
            print(f"  - Creation date: {task.creation_date}")
            print(f"  - Is ghost: {task.is_ghost}")
            print(f"  - Is constructor: {task.is_constructor}")
            print()
'''
        
        with open('debug_tasks.py', 'w') as f:
            f.write(debug_script)
        
        print("Created debug_tasks.py - run it to see what's happening with task processing")
        os.system('python debug_tasks.py')

if __name__ == "__main__":
    main()
