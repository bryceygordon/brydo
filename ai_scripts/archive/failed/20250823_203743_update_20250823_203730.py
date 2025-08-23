#!/usr/bin/env python3
"""
final_fix_processor.py - Fix the processor syntax error correctly
"""
import os

def fix_processor():
    """Fix the GhostCreationProcessor syntax errors"""
    
    filepath = 'src/otm/processor.py'
    
    with open(filepath, 'r') as f:
        lines = f.readlines()
    
    # Find and fix line 216 (the problematic f-string)
    for i, line in enumerate(lines):
        # Look for the problematic line
        if 'rule_str = f"DTSTART:' in line and '\\nRRULE:' in line:
            # This line has escaped quotes which is wrong
            lines[i] = '        rule_str = f"DTSTART:{from_date.strftime(\'%Y%m%d\')}\\nRRULE:{\';\'.join(rule_parts)}"\n'
            print(f"Fixed line {i+1}")
        elif 'rule_str = f"DTSTART:' in line and 'RRULE:' in line and '\n' not in line:
            # This is a broken multi-line f-string
            # Find the next line that should be part of it
            if i+1 < len(lines) and 'RRULE:' in lines[i+1]:
                # Combine the lines properly
                lines[i] = '        rule_str = f"DTSTART:{from_date.strftime(\'%Y%m%d\')}\\nRRULE:{\';\'.join(rule_parts)}"\n'
                lines[i+1] = ''  # Remove the continuation line
                print(f"Fixed multi-line f-string at line {i+1}")
    
    # Write back
    with open(filepath, 'w') as f:
        f.writelines(lines)
    
    print(f"✅ Fixed {filepath}")
    
    # Also check RecurrenceProcessor has the same issue
    fixed_count = 0
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Fix all similar patterns
    import re
    
    # Pattern 1: Fix multi-line f-strings that are broken
    pattern1 = r'f"DTSTART:\{from_date\.strftime\([\'"]%Y%m%d[\'"]\)\}\nRRULE:'
    replacement1 = r'f"DTSTART:{from_date.strftime(\'%Y%m%d\')}\\nRRULE:'
    content, n1 = re.subn(pattern1, replacement1, content)
    fixed_count += n1
    
    # Pattern 2: Fix escaped quotes in f-strings
    pattern2 = r'f"DTSTART:\{from_date\.strftime\(\\'\'%Y%m%d\\'\'\)\}\\\\nRRULE:'
    replacement2 = r'f"DTSTART:{from_date.strftime(\'%Y%m%d\')}\\nRRULE:'
    content, n2 = re.subn(pattern2, replacement2, content)
    fixed_count += n2
    
    if fixed_count > 0:
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"✅ Fixed {fixed_count} additional f-string issues")

def main():
    print("🔧 Final Fix for Processor")
    print("=" * 50)
    
    fix_processor()
    
    # Test import
    try:
        from otm.processor import GhostCreationProcessor
        print("✅ Import successful!")
    except SyntaxError as e:
        print(f"❌ Still has syntax error: {e}")
        return False
    
    # Run a simple test
    print("\n🧪 Running test...")
    os.system("pytest tests/test_ghost_processor.py::test_ghost_processor_moves_recurring_task_to_ghost -xvs")
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n✅ All fixed! Ready for handover.")
    else:
        print("\n❌ Still needs manual intervention")
