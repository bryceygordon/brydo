#!/usr/bin/env python3
"""
Fix syntax error in core.py - extra comma in processors list
"""
import os

def fix_core_syntax_error():
    """Fix the extra comma syntax error in core.py"""
    core_file = "src/otm/core.py"
    
    with open(core_file, 'r') as f:
        content = f.read()
    
    # Fix the double comma issue
    content = content.replace('AliasProcessor(config.aliases_config),,', 'AliasProcessor(config.aliases_config),')
    content = content.replace(',,', ',')  # Fix any other double commas
    
    # Also clean up any trailing commas in lists that might cause issues
    lines = content.split('\n')
    fixed_lines = []
    
    for line in lines:
        # If line has a double comma, fix it
        if ',,' in line:
            line = line.replace(',,', ',')
        fixed_lines.append(line)
    
    with open(core_file, 'w') as f:
        f.write('\n'.join(fixed_lines))
    
    print("✅ Fixed syntax error in core.py")

def main():
    fix_core_syntax_error()
    
    # Test that the syntax is now valid
    try:
        with open("src/otm/core.py", 'r') as f:
            content = f.read()
        compile(content, "src/otm/core.py", 'exec')
        print("✅ core.py syntax is now valid")
    except SyntaxError as e:
        print(f"❌ Syntax error still exists: {e}")

if __name__ == "__main__":
    main()
    
    # Test the project management functionality
    print("\n🧪 Testing project management...")
    os.system("pytest tests/test_project_management.py::TestProjectVirtualTags::test_parent_gets_project_virtual_tag -xvs")
