#!/usr/bin/env python3
"""
Fix the parser/composer issue where task attributes (priority, tags) 
are being parsed out but not composed back properly
"""
import os
import shutil
from datetime import datetime

def main():
    """Fix parser and composer attribute handling"""
    print("🔧 Fixing parser/composer attribute handling...")
    
    # First, let's examine the parsing issue more closely
    parser_path = "src/otm/parser.py"
    parser_backup = f"{parser_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(parser_path, parser_backup)
    
    with open(parser_path, 'r') as f:
        parser_content = f.read()
    
    # The issue is in the parser - when it extracts p:1, it should store priority=1
    # Let's check the priority parsing logic
    print("🔍 Examining priority parsing logic...")
    
    # Look for the priority parsing section
    old_priority_parsing = """        p_match = re.search(r'\\sp:(\\d+)', line)
        priority = 0
        if p_match:
            priority = int(p_match.group(1))
            line = line.replace(p_match.group(0), '')
        else:
            bang_match = re.search(r'(\\s!+)$', line)
            if bang_match:
                priority = len(bang_match.group(1).replace(" ", ""))
                line = line[:bang_match.start()]"""
    
    new_priority_parsing = """        p_match = re.search(r'\\sp:(\\d+)', line)
        priority = 0
        if p_match:
            priority = int(p_match.group(1))
            line = line.replace(p_match.group(0), '').strip()
        else:
            bang_match = re.search(r'(\\s!+)$', line)
            if bang_match:
                priority = len(bang_match.group(1).replace(" ", ""))
                line = line[:bang_match.start()].strip()"""
    
    if old_priority_parsing in parser_content:
        parser_content = parser_content.replace(old_priority_parsing, new_priority_parsing)
        print("✅ Fixed priority parsing to strip whitespace")
    
    with open(parser_path, 'w') as f:
        f.write(parser_content)
    
    # Now let's check the composer - it should add p:X back when composing
    composer_path = "src/otm/composer.py"
    composer_backup = f"{composer_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(composer_path, composer_backup)
    
    with open(composer_path, 'r') as f:
        composer_content = f.read()
    
    # The composer logic looks correct, but let's make sure it's adding priority properly
    print("🔍 Examining composer priority logic...")
    
    # Check if priority is being added back
    if "if task.priority > 0:" in composer_content and "p:{task.priority}" in composer_content:
        print("✅ Composer has priority logic")
    else:
        print("❌ Composer missing priority logic!")
        
    # Let's also check the order of composition - priority should come before tags
    old_composition = """        if task.tags:
            parts.append(" ".join([f"@{tag}" for tag in task.tags]))
        if task.priority > 0:
            parts.append(f"p:{task.priority}")"""
    
    new_composition = """        if task.priority > 0:
            parts.append(f"p:{task.priority}")
        if task.tags:
            parts.append(" ".join([f"@{tag}" for tag in task.tags]))"""
    
    if old_composition in composer_content:
        composer_content = composer_content.replace(old_composition, new_composition)
        print("✅ Fixed composer to add priority before tags")
        
        with open(composer_path, 'w') as f:
            f.write(composer_content)
    
    # Let's also create a more detailed debug script to see exactly what's happening
    debug_script = '''
import sys
sys.path.insert(0, "src")
from otm.parser import Parser
from otm.composer import Composer
from unittest.mock import patch
from datetime import date

print("=== TESTING PARSER AND COMPOSER ===")

# Test the parser directly
parser = Parser()

test_line = "task with priority p:1"
print(f"Input line: '{test_line}'")

# Parse it
tasks = parser.parse_lines([test_line])
task = tasks[0]

print(f"Parsed task:")
print(f"  Description: '{task.description}'")
print(f"  Priority: {task.priority}")
print(f"  Tags: {task.tags}")

# Now test the composer
composer = Composer()
composed_line = composer._compose_line(task)
print(f"Composed line: '{composed_line}'")

# Expected vs actual
expected = "1 task with priority p:1"
print(f"Expected pattern: '{expected}'")
'''
    
    with open('debug_parser_composer.py', 'w') as f:
        f.write(debug_script)
    
    print("\n🧪 Testing parser/composer directly...")
    os.system('python debug_parser_composer.py')
    
    print("\n🧪 Testing end-to-end again...")
    exit_code = os.system('pytest tests/test_end_to_end.py::test_full_process_run -xvs')
    
    if exit_code == 0:
        print("✅ End-to-end test passes!")
    else:
        print("⚠️  Still need to debug further")
        
        # Let's check what the actual vs expected looks like
        print("\n🔍 Let's see the exact difference...")
        os.system('pytest tests/test_end_to_end.py::test_full_process_run -vv')

if __name__ == "__main__":
    main()
