#!/usr/bin/env python3
"""
Fix Archive Tests to Work with New ArchiveProcessor
The tests need to be updated to either:
1. Use the new source_file parameter, OR  
2. Check the returned results instead of re-reading the file
"""

import os
import subprocess

def analyze_test_call_pattern():
    """Look at exactly how the tests are calling ArchiveProcessor"""
    
    print("🔍 Analyzing test call patterns...")
    
    with open("tests/test_segregation_archiving.py", "r") as f:
        content = f.read()
    
    # Find all calls to processor.process
    import re
    process_calls = re.findall(r'processor\.process\([^)]+\)', content)
    
    print("Found processor.process calls:")
    for i, call in enumerate(process_calls):
        print(f"  {i+1}. {call}")
    
    # Check if any tests are checking remaining_tasks vs get_tasks() results
    if "remaining_tasks = processor.process(tasks)" in content:
        print("\n⚠️  Tests call processor.process() but don't use remaining_tasks properly")
        print("    They re-read the file with get_tasks() instead of using remaining_tasks")

def option1_update_tests_to_pass_source_file():
    """Option 1: Update the tests to pass source_file parameter"""
    
    test_path = "tests/test_segregation_archiving.py"
    
    with open(test_path, "r") as f:
        content = f.read()
    
    # Find the specific failing test calls and update them
    old_call_1 = "remaining_tasks = processor.process(tasks)"
    new_call_1 = "remaining_tasks = processor.process(tasks, source_file=str(todo_file))"
    
    # Count how many replacements we'll make
    count = content.count(old_call_1)
    print(f"📝 Found {count} calls to update with source_file parameter")
    
    content = content.replace(old_call_1, new_call_1)
    
    with open(test_path, "w") as f:
        f.write(content)
    
    print("✅ Updated tests to pass source_file parameter")

def option2_fix_the_test_logic():
    """Option 2: Fix the test logic to check the right thing"""
    
    test_path = "tests/test_segregation_archiving.py"
    
    with open(test_path, "r") as f:
        content = f.read()
    
    # Fix test_completed_tasks_move_to_done_file
    old_test_logic_1 = '''        # Check that completed tasks are no longer in todo.txt
        remaining_tasks = get_tasks(str(todo_file))
        remaining_descriptions = [t.description for t in remaining_tasks]
        
        assert "Active task" in remaining_descriptions
        assert "Another active task" in remaining_descriptions
        assert "Completed task one" not in remaining_descriptions
        assert "Completed task two" not in remaining_descriptions'''

    new_test_logic_1 = '''        # Check that completed tasks are no longer in the remaining tasks
        remaining_descriptions = [t.description for t in remaining_tasks]
        
        assert "Active task" in remaining_descriptions
        assert "Another active task" in remaining_descriptions
        assert "Completed task one" not in remaining_descriptions
        assert "Completed task two" not in remaining_descriptions
        
        # Also verify the file was updated by re-reading it
        tasks_from_file = get_tasks(str(todo_file))
        file_descriptions = [t.description for t in tasks_from_file]
        assert "Completed task one" not in file_descriptions
        assert "Completed task two" not in file_descriptions'''

    content = content.replace(old_test_logic_1, new_test_logic_1)
    
    # Fix test_archive_preserves_task_hierarchy  
    old_test_logic_2 = '''        # None should remain in todo
        remaining_tasks = get_tasks(str(todo_file))
        assert len(remaining_tasks) == 0'''

    new_test_logic_2 = '''        # None should remain (check the processor results)
        assert len(remaining_tasks) == 0
        
        # Also verify by re-reading the file
        tasks_from_file = get_tasks(str(todo_file))
        assert len(tasks_from_file) == 0'''

    content = content.replace(old_test_logic_2, new_test_logic_2)
    
    with open(test_path, "w") as f:
        f.write(content)
    
    print("✅ Fixed test logic to check processor results AND file")

def test_our_fix():
    """Test both approaches to see which works"""
    
    print("\n🧪 Testing our fix...")
    
    failing_tests = [
        "tests/test_segregation_archiving.py::TestArchiveProcessor::test_completed_tasks_move_to_done_file",
        "tests/test_segregation_archiving.py::TestArchiveProcessor::test_archive_preserves_task_hierarchy"
    ]
    
    for test in failing_tests:
        test_name = test.split("::")[-1]
        print(f"\n📋 Running: {test_name}")
        
        result = subprocess.run(["pytest", test, "-xvs"], capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ PASSED")
        else:
            print(f"❌ FAILED")
            
            # Look for the specific assertion error
            lines = result.stdout.split('\n')
            for line in lines:
                if "AssertionError:" in line or "assert " in line:
                    print(f"   {line.strip()}")

def verify_archive_processor_works_correctly():
    """Make sure our ArchiveProcessor is working as expected"""
    
    test_code = '''
import sys
sys.path.insert(0, "src")
from otm.processor import ArchiveProcessor
from otm.core import get_tasks
import os

print("=== VERIFYING ARCHIVE PROCESSOR ===")

# Create test scenario exactly like the failing test
todo_content = \"\"\"###---todo---###
1 Active task
x 2 Completed task one
x 3 Completed task two @work
4 Another active task
###---todo end---###\"\"\"

with open("verify_archive.txt", "w") as f:
    f.write(todo_content)

print("Step 1: Load tasks")
tasks = get_tasks("verify_archive.txt")
print(f"Loaded {len(tasks)} tasks")

print("\\nStep 2: Process with ArchiveProcessor (WITH source_file)")
processor = ArchiveProcessor(archive_path="verify_done.txt")
remaining_tasks = processor.process(tasks, source_file="verify_archive.txt")
print(f"Processor returned {len(remaining_tasks)} remaining tasks")

print("\\nStep 3: Re-read file to check if updated")
tasks_after = get_tasks("verify_archive.txt") 
print(f"File now has {len(tasks_after)} tasks")

print("\\nStep 4: Check done.txt")
if os.path.exists("verify_done.txt"):
    with open("verify_done.txt", "r") as f:
        done_content = f.read()
    print(f"Done.txt contents:\\n{done_content}")
else:
    print("No done.txt created")

success = len(remaining_tasks) == 2 and len(tasks_after) == 2
print(f"\\n{'✅ SUCCESS' if success else '❌ FAILED'}: Archive processor working correctly")

# Clean up
for f in ["verify_archive.txt", "verify_done.txt"]:
    if os.path.exists(f):
        os.remove(f)
'''
    
    exec(test_code)

def main():
    print("🎯 Fixing Archive Tests to Work with Updated ArchiveProcessor")
    print("=" * 55)
    
    # Analyze what's happening
    analyze_test_call_pattern()
    
    # Verify our ArchiveProcessor works
    verify_archive_processor_works_correctly()
    
    # Apply both fixes
    option1_update_tests_to_pass_source_file()
    option2_fix_the_test_logic()
    
    # Test the fixes
    test_our_fix()
    
    print("\n✅ Archive test fixes applied!")
    print("The tests should now pass because they:")
    print("1. Pass source_file parameter to ArchiveProcessor")  
    print("2. Check both processor results AND file contents")

if __name__ == "__main__":
    main()
