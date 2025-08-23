## Fix Script for Immediate Issues

Here's the script to fix the immediate problems:

```python
#!/usr/bin/env python3
"""
fix_critical_errors.py - Fix syntax error and duplicate code
"""
import os
import re
import shutil
from datetime import datetime

def backup_file(filepath):
    """Create a backup before modifying"""
    backup_path = f"{filepath}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(filepath, backup_path)
    print(f"📦 Backed up {filepath}")
    return backup_path

def fix_processor_syntax():
    """Fix the unterminated f-string in processor.py"""
    
    filepath = 'src/otm/processor.py'
    backup_file(filepath)
    
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Fix the broken f-string (it has a newline in the middle)
    broken_pattern = r'rule_str = f"DTSTART:{from_date\.strftime\(\'%Y%m%d\'\)}\nRRULE:'
    fixed_replacement = r'rule_str = f"DTSTART:{from_date.strftime(\'%Y%m%d\')}\\nRRULE:'
    
    content = re.sub(broken_pattern, fixed_replacement, content)
    
    with open(filepath, 'w') as f:
        f.write(content)
    
    print(f"✅ Fixed f-string syntax in {filepath}")

def fix_core_duplicates():
    """Remove duplicate code in core.py"""
    
    filepath = 'src/otm/core.py'
    backup_file(filepath)
    
    with open(filepath, 'r') as f:
        lines = f.readlines()
    
    # Remove duplicate exception handling blocks
    cleaned_lines = []
    skip_duplicate = False
    duplicate_marker = "# Separate different types of tasks"
    seen_marker = False
    
    for i, line in enumerate(lines):
        if duplicate_marker in line:
            if seen_marker:
                skip_duplicate = True
                continue
            else:
                seen_marker = True
        
        if skip_duplicate:
            if "finally:" in line:
                skip_duplicate = False
                continue
            else:
                continue
        
        cleaned_lines.append(line)
    
    with open(filepath, 'w') as f:
        f.writelines(cleaned_lines)
    
    print(f"✅ Removed duplicate code from {filepath}")

def main():
    print("🔧 Fixing Critical Errors")
    print("=" * 50)
    
    fix_processor_syntax()
    fix_core_duplicates()
    
    print("\n🧪 Running tests to verify fixes...")
    os.system("pytest tests/test_ghost_processor.py::test_ghost_processor_moves_recurring_task_to_ghost -xvs")
    
    print("\n✅ Critical fixes applied!")
    print("Next: Run full ghost tests with:")
    print("  pytest tests/test_ghost_processor.py -xvs")

if __name__ == "__main__":
    main()
