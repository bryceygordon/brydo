#!/usr/bin/env python3
"""
Fix Reading Tasks from No Section
The issue is that tasks in the ###---no---### section aren't being read back correctly
or aren't maintaining their @@no virtual tags when read back.
"""

import os
import subprocess

def debug_section_writing():
    """Debug what's actually being written to the no section"""
    test_code = '''
import sys
sys.path.insert(0, "src")
from otm.core import process_tasks
from datetime import date
from unittest.mock import patch

# Create a test file
content = """###---todo---###
1 Regular task
2 Task I won't do @@no  
3 Another regular task
4 Also won't do this @@no
###---todo end---###"""

with open("debug_no_section.txt", "w") as f:
    f.write(content)

print("=== BEFORE PROCESSING ===")
with open("debug_no_section.txt", "r") as f:
    print(f.read())

# Process with mocked date
mock_today = date(2025, 8, 22)
with patch('otm.parser.date') as mock_parser_date:
    with patch('otm.processor.date') as mock_processor_date:
        mock_parser_date.today.return_value = mock_today
        mock_processor_date.today.return_value = mock_today
        
        process_tasks("debug_no_section.txt")

print("=== AFTER PROCESSING ===")
with open("debug_no_section.txt", "r") as f:
    result = f.read()
    print(result)

print("=== SECTIONS FOUND ===")
if "###---no---###" in result:
    print("✅ No section exists")
    # Extract no section content
    start = result.find("###---no---###")
    end = result.find("###---no end---###")
    if start >= 0 and end >= 0:
        no_section = result[start:end + len("###---no end---###")]
        print("No section content:")
        print(repr(no_section))
else:
    print("❌ No section missing")

# Clean up
import os
os.remove("debug_no_section.txt")
'''
    
    with open("debug_no_section.py", "w") as f:
        f.write(test_code)
    
    print("🔍 Debugging what gets written to the no section...")
    result = subprocess.run(["python", "debug_no_section.py"], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print("Errors:", result.stderr)
    
    os.remove("debug_no_section.py")

def fix_config_to_read_no_section():
    """Fix Config class to read the 'no' section"""
    config_path = "src/otm/config.py"
    
    with open(config_path, 'r') as f:
        content = f.read()
    
    # Add no_raw to Config.__init__
    old_init = '''        self.tasks_raw = []
        self.ghosts_raw = []
        self.tags_config = {}
        self.aliases_config = {}
        self.constructors_config = {}
        self.defaults_config = {}'''

    new_init = '''        self.tasks_raw = []
        self.ghosts_raw = []
        self.no_raw = []
        self.tags_config = {}
        self.aliases_config = {}
        self.constructors_config = {}
        self.defaults_config = {}'''

    content = content.replace(old_init, new_init)
    
    # Add no_raw extraction to _load_and_parse_file
    old_extraction = '''            self.tasks_raw = self._extract_section(content, 'todo')
            self.ghosts_raw = self._extract_section(content, 'ghosts')'''

    new_extraction = '''            self.tasks_raw = self._extract_section(content, 'todo')
            self.ghosts_raw = self._extract_section(content, 'ghosts')
            self.no_raw = self._extract_section(content, 'no')'''

    content = content.replace(old_extraction, new_extraction)
    
    with open(config_path, 'w') as f:
        f.write(content)
    
    print("✅ Fixed Config to read 'no' section")

def fix_parser_to_handle_no_section():
    """Update Parser to handle no section tasks"""
    parser_path = "src/otm/parser.py"
    
    with open(parser_path, 'r') as f:
        content = f.read()
    
    # Update parse_lines method signature and implementation
    old_parse_lines = '''    def parse_lines(self, tasks_raw: List[str], ghosts_raw: List[str] = None) -> List[Task]:
        tasks = self._parse_task_list(tasks_raw, is_ghost=False)
        ghosts = self._parse_task_list(ghosts_raw or [], is_ghost=True)
        all_tasks = tasks + ghosts
        logger.info(f"Parsed {len(tasks)} regular and {len(ghosts)} ghost tasks.")
        return all_tasks'''

    new_parse_lines = '''    def parse_lines(self, tasks_raw: List[str], ghosts_raw: List[str] = None, no_raw: List[str] = None) -> List[Task]:
        tasks = self._parse_task_list(tasks_raw, is_ghost=False)
        ghosts = self._parse_task_list(ghosts_raw or [], is_ghost=True)
        no_tasks = self._parse_task_list(no_raw or [], is_ghost=False, is_no_section=True)
        all_tasks = tasks + ghosts + no_tasks
        logger.info(f"Parsed {len(tasks)} regular, {len(ghosts)} ghost, and {len(no_tasks)} no tasks.")
        return all_tasks'''

    content = content.replace(old_parse_lines, new_parse_lines)
    
    # Update _parse_task_list to handle no section
    old_parse_task_list = '''    def _parse_task_list(self, raw_lines: List[str], is_ghost: bool) -> List[Task]:'''

    new_parse_task_list = '''    def _parse_task_list(self, raw_lines: List[str], is_ghost: bool, is_no_section: bool = False) -> List[Task]:'''

    content = content.replace(old_parse_task_list, new_parse_task_list)
    
    # Add @@no virtual tag to no section tasks
    old_ghost_tag_logic = '''        # Add @@ghost virtual tag to all ghost section tasks
        if is_ghost:
            for task in tasks:
                if "@@ghost" not in task.virtual_tags:
                    task.virtual_tags.append("@@ghost")
        
        return tasks'''

    new_ghost_tag_logic = '''        # Add @@ghost virtual tag to all ghost section tasks
        if is_ghost:
            for task in tasks:
                if "@@ghost" not in task.virtual_tags:
                    task.virtual_tags.append("@@ghost")
        
        # Add @@no virtual tag to all no section tasks
        if is_no_section:
            for task in tasks:
                if "@@no" not in task.virtual_tags:
                    task.virtual_tags.append("@@no")
                # Also set the is_no_task flag for consistency
                task.is_no_task = True
        
        return tasks'''

    content = content.replace(old_ghost_tag_logic, new_ghost_tag_logic)
    
    with open(parser_path, 'w') as f:
        f.write(content)
    
    print("✅ Fixed Parser to handle no section tasks")

def fix_get_tasks_to_include_no_section():
    """Update get_tasks to pass no_raw to parser"""
    core_path = "src/otm/core.py"
    
    with open(core_path, 'r') as f:
        content = f.read()
    
    # Update the parser.parse_lines call in get_tasks
    old_parse_call = '''    tasks = parser.parse_lines(config.tasks_raw, config.ghosts_raw)'''

    new_parse_call = '''    tasks = parser.parse_lines(config.tasks_raw, config.ghosts_raw, config.no_raw)'''

    content = content.replace(old_parse_call, new_parse_call)
    
    with open(core_path, 'w') as f:
        f.write(content)
    
    print("✅ Fixed get_tasks to include no section")

def test_round_trip():
    """Test the complete round trip: parse -> process -> write -> read"""
    test_code = '''
import sys
sys.path.insert(0, "src")
from otm.core import process_tasks, get_tasks
from datetime import date
from unittest.mock import patch

# Create test file
content = """###---todo---###
1 Regular task
2 Task I won't do @@no  
3 Another regular task
4 Also won't do this @@no
###---todo end---###"""

with open("test_roundtrip.txt", "w") as f:
    f.write(content)

print("=== INITIAL READ ===")
tasks = get_tasks("test_roundtrip.txt")
for task in tasks:
    print(f"Task: '{task.description}' - Virtual tags: {task.virtual_tags}")

print("\\n=== PROCESSING ===")
mock_today = date(2025, 8, 22)
with patch('otm.parser.date') as mock_parser_date:
    with patch('otm.processor.date') as mock_processor_date:
        mock_parser_date.today.return_value = mock_today
        mock_processor_date.today.return_value = mock_today
        
        process_tasks("test_roundtrip.txt")

print("\\n=== AFTER PROCESSING - FILE CONTENT ===")
with open("test_roundtrip.txt", "r") as f:
    content = f.read()
    print(content)

print("\\n=== AFTER PROCESSING - PARSED TASKS ===")
tasks = get_tasks("test_roundtrip.txt")
for task in tasks:
    print(f"Task: '{task.description}' - Virtual tags: {task.virtual_tags} - is_no_task: {getattr(task, 'is_no_task', False)}")

no_tasks = [t for t in tasks if "@@no" in t.virtual_tags]
print(f"\\nFound {len(no_tasks)} @@no tasks after round trip")

# Clean up
import os
os.remove("test_roundtrip.txt")
'''
    
    with open("test_roundtrip.py", "w") as f:
        f.write(test_code)
    
    print("\n🔄 Testing complete round trip...")
    result = subprocess.run(["python", "test_roundtrip.py"], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print("Errors:", result.stderr)
    
    os.remove("test_roundtrip.py")

def run_the_failing_test():
    """Run the specific test that was failing"""
    print("\n🧪 Testing the no tasks move to no section...")
    
    result = subprocess.run([
        "pytest", 
        "tests/test_segregation_archiving.py::TestNoTaskProcessor::test_no_tasks_move_to_no_section",
        "-xvs"
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ test_no_tasks_move_to_no_section PASSED!")
    else:
        print("❌ test_no_tasks_move_to_no_section still failing")
        # Show key error info
        lines = result.stdout.split('\n')
        for line in lines:
            if 'assert' in line and ('>' in line or 'E ' in line):
                print(f"   {line.strip()}")

def main():
    print("🔧 Fixing No Section Reading")
    print("=" * 30)
    
    # Debug what's happening first
    debug_section_writing()
    
    # Apply the fixes
    fix_config_to_read_no_section()
    fix_parser_to_handle_no_section()
    fix_get_tasks_to_include_no_section()
    
    # Test the round trip
    test_round_trip()
    
    # Run the failing test
    run_the_failing_test()
    
    print("\n✅ No section reading fixes applied!")

if __name__ == "__main__":
    main()
