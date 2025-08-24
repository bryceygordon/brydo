#!/usr/bin/env python3
"""
Fix @@no Tag Detection and Processing
The issue is that @@no tags in descriptions aren't being converted to virtual tags
"""

import os
import subprocess

def fix_status_processor_no_detection():
    """Fix StatusProcessor to properly handle @@no tags in descriptions and regular tags"""
    processor_path = "src/otm/processor.py"
    
    with open(processor_path, 'r') as f:
        content = f.read()
    
    # Find the StatusProcessor.process method
    old_status_process = '''class StatusProcessor:
    def process(self, tasks: List[Task]):
        today = date.today()
        for task in tasks:
            if task.due_date:
                if task.due_date < today: task.virtual_tags.append("@@overdue")
                elif task.due_date == today: task.virtual_tags.append("@@due")
                else: task.virtual_tags.append("@@upcoming")
            if task.start_date and task.start_date > today: task.virtual_tags.append("@@notyet")
            if task.description.startswith('w '):
                task.virtual_tags.append("@@waiting")
                task.description = task.description[2:]
            if task.description.startswith('n '):
                task.virtual_tags.append("@@no")
                task.description = task.description[2:]
            
            # Also handle explicit @@no in description
            if "@@no" in task.description:
                if "@@no" not in task.virtual_tags:
                    task.virtual_tags.append("@@no")
                # Remove @@no from description to avoid duplication
                task.description = task.description.replace(" @@no", "").replace("@@no", "").strip()'''

    new_status_process = '''class StatusProcessor:
    def process(self, tasks: List[Task]):
        today = date.today()
        for task in tasks:
            if task.due_date:
                if task.due_date < today: task.virtual_tags.append("@@overdue")
                elif task.due_date == today: task.virtual_tags.append("@@due")
                else: task.virtual_tags.append("@@upcoming")
            if task.start_date and task.start_date > today: task.virtual_tags.append("@@notyet")
            if task.description.startswith('w '):
                task.virtual_tags.append("@@waiting")
                task.description = task.description[2:]
            if task.description.startswith('n '):
                task.virtual_tags.append("@@no")
                task.description = task.description[2:]
            
            # Handle explicit @@no in description
            if "@@no" in task.description:
                if "@@no" not in task.virtual_tags:
                    task.virtual_tags.append("@@no")
                # Remove @@no from description to avoid duplication
                task.description = task.description.replace(" @@no", "").replace("@@no", "").strip()
            
            # IMPORTANT: Also check regular tags for @@no pattern
            # The parser might put @@no in regular tags instead of virtual_tags
            for tag in task.tags[:]:  # Use slice to avoid modification during iteration
                if tag == "no" or tag == "@@no":
                    if "@@no" not in task.virtual_tags:
                        task.virtual_tags.append("@@no")
                    # Remove from regular tags since it's now a virtual tag
                    if tag in task.tags:
                        task.tags.remove(tag)'''

    content = content.replace(old_status_process, new_status_process)
    
    with open(processor_path, 'w') as f:
        f.write(content)
    
    print("✅ Fixed StatusProcessor to handle @@no tags in regular tags")

def fix_parser_no_tag_handling():
    """Fix the parser to handle @@no tags properly"""
    parser_path = "src/otm/parser.py"
    
    with open(parser_path, 'r') as f:
        content = f.read()
    
    # Find the tag extraction part and make it handle @@ tags specially
    old_tag_extraction = '''        tags = re.findall(r'@(\\S+)', line)
        line = re.sub(r'@(\\S+)', r'\\1', line)'''

    new_tag_extraction = '''        # Extract regular tags (single @) and virtual tags (double @@)
        all_tags = re.findall(r'@@?(\\S+)', line)
        tags = []
        virtual_tags = []
        
        for tag in all_tags:
            if line.count(f"@@{tag}") > 0:
                # This is a virtual tag (@@)
                virtual_tags.append(f"@@{tag}")
                line = line.replace(f"@@{tag}", "").strip()
            elif line.count(f"@{tag}") > 0:
                # This is a regular tag (@)
                tags.append(tag)
                line = re.sub(f'@{re.escape(tag)}', '', line)
        
        line = re.sub(r'\\s+', ' ', line).strip()  # Clean up extra spaces'''

    content = content.replace(old_tag_extraction, new_tag_extraction)
    
    # Also need to update the Task creation to include virtual_tags
    old_task_creation = '''return Task(raw_line=raw_line, description=line.strip(), is_completed=is_completed, indentation_level=indent // 4, number=number, creation_date=c, due_date=d, start_date=s, is_ghost=is_ghost, recurrence=recurrence, next_recurrence_date=rd, tags=tags, priority=priority, is_constructor=is_constructor, postpone_rule=postpone_rule)'''

    new_task_creation = '''return Task(raw_line=raw_line, description=line.strip(), is_completed=is_completed, indentation_level=indent // 4, number=number, creation_date=c, due_date=d, start_date=s, is_ghost=is_ghost, recurrence=recurrence, next_recurrence_date=rd, tags=tags, virtual_tags=virtual_tags, priority=priority, is_constructor=is_constructor, postpone_rule=postpone_rule)'''

    content = content.replace(old_task_creation, new_task_creation)
    
    with open(parser_path, 'w') as f:
        f.write(content)
    
    print("✅ Fixed parser to handle @@no tags as virtual tags")

def test_no_tag_processing():
    """Test our @@no tag processing fix"""
    test_code = '''
import sys
sys.path.insert(0, "src")
from otm.parser import Parser
from otm.processor import StatusProcessor, NoTaskProcessor
from datetime import date

# Test both formats of @@no
raw_lines = [
    "1 Regular task", 
    "2 Task I won't do @@no",  # @@no in description
    "3 Another task @no"       # @no as regular tag
]

parser = Parser()
tasks = parser.parse_lines(raw_lines)

print("After parsing:")
for task in tasks:
    print(f"Task: '{task.description}' - Tags: {task.tags} - Virtual tags: {task.virtual_tags}")

# Run StatusProcessor
status_processor = StatusProcessor()
status_processor.process(tasks)

print("\\nAfter StatusProcessor:")
for task in tasks:
    print(f"Task: '{task.description}' - Tags: {task.tags} - Virtual tags: {task.virtual_tags}")

# Run NoTaskProcessor
no_processor = NoTaskProcessor()
no_processor.process(tasks)

print("\\nAfter NoTaskProcessor:")
for task in tasks:
    is_no = getattr(task, 'is_no_task', False)
    print(f"Task: '{task.description}' - is_no_task: {is_no} - Virtual tags: {task.virtual_tags}")

# Count @@no tasks
no_tasks = [t for t in tasks if "@@no" in t.virtual_tags]
print(f"\\nFound {len(no_tasks)} @@no tasks")
'''
    
    with open("test_no_fix.py", "w") as f:
        f.write(test_code)
    
    print("\n🔍 Testing @@no tag processing after fix...")
    result = subprocess.run(["python", "test_no_fix.py"], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print("Errors:", result.stderr)
    
    # Clean up
    os.remove("test_no_fix.py")

def run_failing_tests():
    """Run the failing tests to see if we've fixed them"""
    print("\n🧪 Testing the failing segregation tests...")
    
    tests = [
        "tests/test_segregation_archiving.py::TestNoTaskProcessor::test_no_tasks_move_to_no_section",
        "tests/test_segregation_archiving.py::TestSectionManagement::test_missing_sections_created_automatically"
    ]
    
    for test in tests:
        print(f"\n📋 Running: {test.split('::')[-1]}")
        result = subprocess.run(["pytest", test, "-xvs"], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ PASSED")
        else:
            print("❌ FAILED")
            # Show key error lines
            for line in result.stdout.split('\\n'):
                if 'assert' in line and ('Error:' in line or '>' in line):
                    print(f"   {line.strip()}")

def main():
    print("🎯 Fixing @@no Tag Detection and Processing")
    print("=" * 45)
    
    # Apply the targeted fixes
    fix_status_processor_no_detection()
    fix_parser_no_tag_handling()
    
    # Test in isolation
    test_no_tag_processing()
    
    # Run the failing tests
    run_failing_tests()
    
    print("\\n✅ @@no tag processing fixes applied!")
    print("The key issue was that @@no tags weren't being moved to virtual_tags properly.")

if __name__ == "__main__":
    main()
