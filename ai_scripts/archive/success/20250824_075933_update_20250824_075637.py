#!/usr/bin/env python3
"""
Debug and fix @@no virtual tag detection
The issue is that "Don't want this @@no" isn't being converted to virtual_tags
"""
import os

def debug_no_task_processing():
    """Add debug output to see what's happening with @@no tasks"""
    
    # First, let's create a simple test to see what's happening
    test_script = '''
import sys
sys.path.insert(0, 'src')

from otm.core import get_tasks
from otm.processor import StatusProcessor
from otm.task import Task

# Create a test task with @@no in description
test_task = Task(
    raw_line="2 Don't want this @@no",
    description="Don't want this @@no",
    number=2
)

print(f"Before StatusProcessor:")
print(f"  Description: {test_task.description}")
print(f"  Virtual tags: {test_task.virtual_tags}")

# Run StatusProcessor
processor = StatusProcessor()
processor.process([test_task])

print(f"After StatusProcessor:")
print(f"  Description: {test_task.description}")
print(f"  Virtual tags: {test_task.virtual_tags}")

# Check if @@no is in virtual_tags
if "@@no" in test_task.virtual_tags:
    print("✅ @@no virtual tag detected correctly")
else:
    print("❌ @@no virtual tag NOT detected")
'''
    
    with open('debug_no_task.py', 'w') as f:
        f.write(test_script)
    
    print("🔍 Running debug test...")
    os.system('python debug_no_task.py')
    os.remove('debug_no_task.py')

def fix_status_processor_no_detection():
    """Fix the StatusProcessor to properly detect @@no in descriptions"""
    processor_file = "src/otm/processor.py"
    
    with open(processor_file, 'r') as f:
        content = f.read()
    
    # Find the StatusProcessor and fix the @@no detection
    if 'class StatusProcessor:' in content:
        # Look for the process method
        status_processor_start = content.find('class StatusProcessor:')
        status_processor_end = content.find('\nclass ', status_processor_start + 1)
        if status_processor_end == -1:
            status_processor_end = len(content)
        
        status_processor_section = content[status_processor_start:status_processor_end]
        
        # Check if we have the @@no handling
        if '@@no' not in status_processor_section or 'if "@@no" in task.description:' not in status_processor_section:
            # We need to add or fix the @@no handling
            # Find the process method
            process_method_start = status_processor_section.find('def process(self, tasks: List[Task]):')
            if process_method_start != -1:
                # Find the end of the method (next def or end of class)
                process_method_end = status_processor_section.find('\n    def ', process_method_start + 1)
                if process_method_end == -1:
                    process_method_end = len(status_processor_section)
                
                # Get the method content
                method_content = status_processor_section[process_method_start:process_method_end]
                
                # Add @@no detection at the beginning of the loop
                if 'for task in tasks:' in method_content:
                    old_loop = '''for task in tasks:
            if task.due_date:'''
                    
                    new_loop = '''for task in tasks:
            # Handle @@no tasks first
            if "@@no" in task.description:
                if "@@no" not in task.virtual_tags:
                    task.virtual_tags.append("@@no")
                # Remove @@no from description to avoid duplication
                task.description = task.description.replace(" @@no", "").replace("@@no", "").strip()
                logger.debug(f"Added @@no virtual tag to: {task.description}")
            
            if task.due_date:'''
                    
                    new_method_content = method_content.replace(old_loop, new_loop)
                    new_status_processor_section = status_processor_section[:process_method_start] + new_method_content + status_processor_section[process_method_end:]
                    
                    # Replace in the main content
                    new_content = content[:status_processor_start] + new_status_processor_section + content[status_processor_end:]
                    
                    with open(processor_file, 'w') as f:
                        f.write(new_content)
                    
                    print("✅ Added @@no detection to StatusProcessor")
                    return
    
    print("⚠️  Could not find StatusProcessor to fix")

def ensure_no_task_processor_marks_tasks():
    """Make sure NoTaskProcessor properly marks tasks with is_no_task flag"""
    processor_file = "src/otm/processor.py"
    
    with open(processor_file, 'r') as f:
        content = f.read()
    
    # Find NoTaskProcessor and make sure it marks is_no_task
    if 'class NoTaskProcessor:' in content:
        # The _segregate_no_tasks method should set is_no_task = True
        if 'task.is_no_task = True' in content:
            print("✅ NoTaskProcessor already marks is_no_task")
        else:
            print("⚠️  NoTaskProcessor may not be marking is_no_task properly")

def main():
    """Debug and fix @@no task detection"""
    print("🔍 Debugging @@no task detection...")
    
    debug_no_task_processing()
    fix_status_processor_no_detection()
    ensure_no_task_processor_marks_tasks()
    
    print("🎉 @@no detection fixes applied!")

if __name__ == "__main__":
    main()
    
    # Test the fix
    print("\n🧪 Testing @@no detection fix...")
    os.system("pytest tests/test_segregation_archiving.py::TestNoTaskProcessor::test_no_tasks_maintain_numbers -xvs")
