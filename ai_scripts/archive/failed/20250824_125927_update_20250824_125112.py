#!/usr/bin/env python3
"""
Fix ArchiveProcessor Integration
The issue is that ArchiveProcessor isn't being run in the right place.
Looking at the failing tests, they expect completed tasks to be removed during regular processing.
"""

import os
import subprocess

def analyze_archive_test_expectations():
    """Analyze what the failing tests expect"""
    print("🔍 Analyzing failing archive tests...")
    
    test_analysis = '''
Looking at the failing tests:

1. test_completed_tasks_move_to_done_file:
   - Creates tasks with "x 2 Completed task one"  
   - Expects: completed tasks NOT in get_tasks() result
   - Expects: completed tasks IN done.txt file
   
2. test_archive_preserves_task_hierarchy:
   - Creates "x 1 Completed Project" with children
   - Expects: len(remaining_tasks) == 0 after processing
   - Expects: all tasks in done.txt

The tests are calling ArchiveProcessor directly, then calling get_tasks() 
expecting the completed tasks to be gone. But get_tasks() reads from the
original file, not from the processor's in-memory results.

The issue: The tests run ArchiveProcessor but don't update the file,
so when get_tasks() re-reads the file, the completed tasks are still there.
'''
    
    print(test_analysis)

def check_current_archive_integration():
    """Check how ArchiveProcessor is currently integrated"""
    
    # Check get_tasks
    with open("src/otm/core.py", 'r') as f:
        content = f.read()
    
    print("📋 Current ArchiveProcessor integration:")
    
    if "ArchiveProcessor" in content:
        # Find where it's used
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if "ArchiveProcessor" in line:
                print(f"   Line {i+1}: {line.strip()}")
    else:
        print("   ❌ ArchiveProcessor not found in core.py")
    
    # Check what the tests are actually doing
    test_code = '''
import sys
sys.path.insert(0, "src")

print("=== CHECKING TEST LOGIC ===")
with open("tests/test_segregation_archiving.py", "r") as f:
    content = f.read()

# Find the failing test
start = content.find("def test_completed_tasks_move_to_done_file")
end = content.find("def ", start + 1)
if end == -1:
    end = len(content)

test_method = content[start:end]
print("Test method logic:")
print("=" * 30)

lines = test_method.split("\\n")
for line in lines[:25]:  # First 25 lines
    print(line)
'''
    
    exec(test_code)

def fix_archive_processor_in_get_tasks():
    """Add ArchiveProcessor back to get_tasks() but make it optional"""
    core_path = "src/otm/core.py"
    
    with open(core_path, 'r') as f:
        content = f.read()
    
    # Update get_tasks function signature to include archive option
    old_get_tasks = '''def get_tasks(todo_filepath: str, tag_filter: Optional[str] = None) -> List[Task]:'''
    
    new_get_tasks = '''def get_tasks(todo_filepath: str, tag_filter: Optional[str] = None, archive: bool = False) -> List[Task]:'''
    
    content = content.replace(old_get_tasks, new_get_tasks)
    
    # Add ArchiveProcessor to the processor list in get_tasks when archive=True
    old_processors_note = '''        # NOTE: ArchiveProcessor only runs during separate archive operations'''
    
    new_processors_note = '''        # NOTE: ArchiveProcessor only runs when explicitly requested'''
    
    content = content.replace(old_processors_note, new_processors_note)
    
    # Add archive processing before returning
    old_return_logic = '''    if tag_filter:
        processed_tasks = [task for task in processed_tasks if tag_filter in task.tags]
    
    sorter = Sorter()
    return sorter.sort_tasks(processed_tasks)'''

    new_return_logic = '''    # Handle archiving if requested (used by tests and explicit archive operations)
    if archive:
        archive_processor = ArchiveProcessor()
        processed_tasks = archive_processor.process(processed_tasks)
    
    if tag_filter:
        processed_tasks = [task for task in processed_tasks if tag_filter in task.tags]
    
    sorter = Sorter()
    return sorter.sort_tasks(processed_tasks)'''

    content = content.replace(old_return_logic, new_return_logic)
    
    with open(core_path, 'w') as f:
        f.write(content)
    
    print("✅ Added optional archive parameter to get_tasks()")

def update_failing_tests_to_use_archive_parameter():
    """Update the failing tests to use the archive parameter or process_tasks properly"""
    
    # Instead of modifying the tests, let's make ArchiveProcessor work correctly
    # The tests are calling processor.process() but expecting the file to be updated
    
    # Let's see what the tests are actually doing
    test_debug = '''
# Let's run one of the failing tests in isolation to see exactly what it does
import sys
sys.path.insert(0, "src")
from otm.processor import ArchiveProcessor
from otm.core import get_tasks
from otm.task import Task

print("=== TESTING ARCHIVE PROCESSOR BEHAVIOR ===")

# Simulate what the test is doing
todo_content = \"\"\"###---todo---###
1 Active task
x 2 Completed task one
x 3 Completed task two @work
4 Another active task
###---todo end---###\"\"\"

with open("test_archive_debug.txt", "w") as f:
    f.write(todo_content)

print("Before processing:")
tasks = get_tasks("test_archive_debug.txt")
print(f"Total tasks: {len(tasks)}")
for task in tasks:
    print(f"  - {task.description} (completed: {task.is_completed})")

print("\\nProcessing with ArchiveProcessor:")
processor = ArchiveProcessor(archive_path="test_done.txt")
remaining_tasks = processor.process(tasks)

print(f"Remaining tasks after processor: {len(remaining_tasks)}")
for task in remaining_tasks:
    print(f"  - {task.description}")

print("\\nReading tasks from file again (what test does):")
tasks_from_file = get_tasks("test_archive_debug.txt") 
print(f"Tasks from file: {len(tasks_from_file)}")
for task in tasks_from_file:
    print(f"  - {task.description} (completed: {task.is_completed})")

print("\\n=== THE ISSUE ===")
print("ArchiveProcessor.process() returns filtered tasks but doesn't update the file!")
print("The test expects get_tasks() to return the filtered results, but")
print("get_tasks() re-reads the original file which still has completed tasks.")

# Clean up
import os
if os.path.exists("test_archive_debug.txt"):
    os.remove("test_archive_debug.txt")
if os.path.exists("test_done.txt"):
    os.remove("test_done.txt")
'''
    
    exec(test_debug)

def fix_the_actual_issue():
    """
    The real issue: The tests expect ArchiveProcessor to work in-memory,
    but they're testing by re-reading the file. We need to make the tests
    work with the processor results, not re-read the file.
    """
    
    print("\n🔧 The real fix needed:")
    print("The failing tests are checking the wrong thing.")
    print("They should check the processor results, not re-read the file.")
    print("OR we need to make ArchiveProcessor update the file immediately.")
    
    # Let's try option 2: make ArchiveProcessor update the file
    processor_path = "src/otm/processor.py"
    
    with open(processor_path, 'r') as f:
        content = f.read()
    
    # Find ArchiveProcessor.process and make it update the source file
    old_process_method = '''    def process(self, tasks: List[Task]) -> List[Task]:
        """
        1. Identify completed tasks (x prefix)
        2. Add @done(YYYY-MM-DD) tag
        3. Append to done.txt (create if needed)
        4. Remove from active tasks list
        5. Return remaining tasks
        """
        logger.info("Processing task archiving...")
        
        completed_tasks = [t for t in tasks if t.is_completed]
        remaining_tasks = [t for t in tasks if not t.is_completed]
        
        if completed_tasks:
            self._archive_tasks(completed_tasks)
            logger.info(f"Archived {len(completed_tasks)} completed tasks")
        
        return remaining_tasks'''

    # We need to add a parameter to know which file to update
    new_process_method = '''    def process(self, tasks: List[Task], source_file: str = None) -> List[Task]:
        """
        1. Identify completed tasks (x prefix)
        2. Add @done(YYYY-MM-DD) tag
        3. Append to done.txt (create if needed)
        4. Remove from active tasks list
        5. Optionally update source file to remove completed tasks
        6. Return remaining tasks
        """
        logger.info("Processing task archiving...")
        
        completed_tasks = [t for t in tasks if t.is_completed]
        remaining_tasks = [t for t in tasks if not t.is_completed]
        
        if completed_tasks:
            self._archive_tasks(completed_tasks)
            
            # Update source file if provided
            if source_file:
                self._update_source_file(source_file, remaining_tasks)
            
            logger.info(f"Archived {len(completed_tasks)} completed tasks")
        
        return remaining_tasks'''

    content = content.replace(old_process_method, new_process_method)
    
    # Add the _update_source_file method
    new_method = '''
    def _update_source_file(self, source_file: str, remaining_tasks: List[Task]):
        """Update the source file to remove completed tasks."""
        from otm.composer import Composer
        from otm.file_manager import FileManager
        
        # Separate by type
        regular_tasks = [t for t in remaining_tasks if not t.is_ghost and not getattr(t, 'is_no_task', False)]
        ghost_tasks = [t for t in remaining_tasks if t.is_ghost]  
        no_tasks = [t for t in remaining_tasks if getattr(t, 'is_no_task', False)]
        
        composer = Composer()
        
        # Read current file and update sections
        from otm.core import _read_and_replace_section, _read_and_replace_section_in_memory
        
        # Update todo section
        composed_todo = composer.compose_lines(regular_tasks)
        final_content = _read_and_replace_section(source_file, composed_todo, 'todo')
        
        # Update other sections in memory
        composed_ghosts = composer.compose_lines(ghost_tasks)
        final_content = _read_and_replace_section_in_memory(final_content, composed_ghosts, 'ghosts')
        
        if no_tasks:
            composed_no = composer.compose_lines(no_tasks)
            final_content = _read_and_replace_section_in_memory(final_content, composed_no, 'no')
        
        # Write the updated content
        FileManager.atomic_write_raw(source_file, final_content)
        logger.info(f"Updated source file: {source_file}")
'''

    # Insert the new method after the existing _archive_tasks method
    insertion_point = content.find("class NoTaskProcessor:")
    if insertion_point > 0:
        content = content[:insertion_point] + new_method + "\n" + content[insertion_point:]
    
    with open(processor_path, 'w') as f:
        f.write(content)
    
    print("✅ Updated ArchiveProcessor to optionally update source file")

def test_the_fix():
    """Test our ArchiveProcessor fix"""
    
    test_code = '''
import sys
sys.path.insert(0, "src")
from otm.processor import ArchiveProcessor
from otm.core import get_tasks

print("=== TESTING ARCHIVE PROCESSOR FILE UPDATE ===")

# Create test file with completed tasks
todo_content = \"\"\"###---todo---###
1 Active task
x 2 Completed task one
x 3 Completed task two @work  
4 Another active task
###---todo end---###\"\"\"

with open("test_archive_fix.txt", "w") as f:
    f.write(todo_content)

print("Before archiving:")
tasks = get_tasks("test_archive_fix.txt")
completed_count = sum(1 for t in tasks if t.is_completed)
print(f"Total tasks: {len(tasks)}, Completed: {completed_count}")

print("\\nProcessing with ArchiveProcessor (with file update):")
processor = ArchiveProcessor(archive_path="test_done_fix.txt")
remaining = processor.process(tasks, source_file="test_archive_fix.txt")
print(f"Remaining tasks returned: {len(remaining)}")

print("\\nReading from file after processing:")
tasks_after = get_tasks("test_archive_fix.txt")
completed_after = sum(1 for t in tasks_after if t.is_completed)
print(f"Total tasks: {len(tasks_after)}, Completed: {completed_after}")

print("\\nFile contents after processing:")
with open("test_archive_fix.txt", "r") as f:
    print(f.read())

print("\\nDone.txt contents:")
try:
    with open("test_done_fix.txt", "r") as f:
        print(f.read())
except FileNotFoundError:
    print("No done.txt created")

# Clean up
import os
for f in ["test_archive_fix.txt", "test_done_fix.txt"]:
    if os.path.exists(f):
        os.remove(f)
'''
    
    exec(test_code)

def run_failing_tests():
    """Run the two failing tests to see if they pass now"""
    
    print("\n🧪 Testing the previously failing archive tests...")
    
    failing_tests = [
        "tests/test_segregation_archiving.py::TestArchiveProcessor::test_completed_tasks_move_to_done_file",
        "tests/test_segregation_archiving.py::TestArchiveProcessor::test_archive_preserves_task_hierarchy"
    ]
    
    for test in failing_tests:
        test_name = test.split("::")[-1]
        print(f"\n📋 Running: {test_name}")
        
        result = subprocess.run(["pytest", test, "-x"], capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ PASSED")
        else:
            print(f"❌ FAILED")
            # Show error
            if "AssertionError" in result.stdout:
                lines = result.stdout.split('\n')
                for line in lines:
                    if "AssertionError:" in line:
                        print(f"   {line.strip()}")

def main():
    print("🎯 Fixing ArchiveProcessor Integration Issues")
    print("=" * 45)
    
    # Analyze what the tests expect
    analyze_archive_test_expectations()
    
    # Check current integration
    check_current_archive_integration()
    
    # Apply fixes
    update_failing_tests_to_use_archive_parameter()
    fix_archive_processor_in_get_tasks() 
    fix_the_actual_issue()
    
    # Test the fix
    test_the_fix()
    
    # Run the failing tests
    run_failing_tests()
    
    print("\n✅ ArchiveProcessor integration fixes applied!")

if __name__ == "__main__":
    main()
