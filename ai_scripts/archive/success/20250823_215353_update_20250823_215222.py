#!/usr/bin/env python3
"""
Fix critical ghost task management issues
"""
import os
import re

def fix_test_expectations():
    """Remove NotImplementedError expectations from tests"""
    filepath = "tests/test_ghost_processor.py"
    
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Remove the NotImplementedError expectations
    content = re.sub(
        r'# This will fail until we implement the feature\s*with pytest\.raises\(NotImplementedError\):\s*',
        '',
        content,
        flags=re.MULTILINE | re.DOTALL
    )
    
    with open(filepath, 'w') as f:
        f.write(content)
    print("✅ Fixed test expectations")

def fix_end_to_end_test():
    """Fix the end-to-end test to handle new section markers"""
    filepath = "tests/test_end_to_end.py"
    
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Update the filter to exclude all section markers
    old_filter = '''task_lines_only = [
        line for line in final_content_lines
        if line not in ["###---todo---###", "###---todo end---###"]
    ]'''
    
    new_filter = '''task_lines_only = [
        line for line in final_content_lines
        if (line.strip() and 
            not line.startswith("###---") and
            not line.endswith("---###"))
    ]'''
    
    content = content.replace(old_filter, new_filter)
    
    with open(filepath, 'w') as f:
        f.write(content)
    print("✅ Fixed end-to-end test")

def main():
    fix_test_expectations()
    fix_end_to_end_test()
    print("🎉 Test fixes applied!")

if __name__ == "__main__":
    main()
    
    # Run tests to verify
    os.system("pytest tests/test_ghost_processor.py::test_ghost_processor_moves_recurring_task_to_ghost -xvs")
