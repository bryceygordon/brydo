#!/usr/bin/env python3
"""
Fix critical ghost task management issues
"""
import os
import re

def fix_processor_syntax():
    """Fix the f-string syntax error in processor.py"""
    filepath = "src/otm/processor.py"
    
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Fix the broken f-string
    content = content.replace(
        'rule_str = f"DTSTART:{from_date.strftime(\'%Y%m%d\')}\nRRULE:{\';\'.join(rule_parts)}"',
        'rule_str = f"DTSTART:{from_date.strftime(\'%Y%m%d\')}\\nRRULE:{\';\\'.join(rule_parts)}"'
    )
    
    with open(filepath, 'w') as f:
        f.write(content)
    print("✅ Fixed processor.py syntax")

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
        flags=re.MULTILINE
    )
    
    with open(filepath, 'w') as f:
        f.write(content)
    print("✅ Fixed test expectations")

def main():
    fix_processor_syntax()
    fix_test_expectations()
    print("🎉 Critical fixes applied!")

if __name__ == "__main__":
    main()
    
    # Run tests
    os.system("pytest tests/test_ghost_processor.py -xvs")
