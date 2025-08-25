#!/usr/bin/env python3
"""
Fix the indentation error in CLI around line 74-75
"""

def main():
    """Fix CLI indentation."""
    
    print("🔧 Fixing CLI indentation error...")
    
    # Read the CLI file
    with open("src/otm/cli.py", 'r') as f:
        lines = f.readlines()
    
    # Look for the problematic area around line 74-75
    print("🔍 Examining lines around 70-80...")
    
    for i in range(max(0, 70), min(len(lines), 85)):
        print(f"{i+1:2d}: {repr(lines[i])}")
    
    # Look for try/except block issues and fix common patterns
    fixed_lines = []
    i = 0
    
    while i < len(lines):
        line = lines[i]
        
        # Check for try: followed by unindented line
        if line.strip().endswith('try:'):
            fixed_lines.append(line)
            i += 1
            
            # Next line should be indented
            if i < len(lines):
                next_line = lines[i]
                if next_line.strip() and not next_line.startswith('    ') and not next_line.startswith('\t'):
                    # Fix indentation
                    print(f"🔧 Fixing indentation on line {i+1}")
                    fixed_lines.append('        ' + next_line.lstrip())
                else:
                    fixed_lines.append(next_line)
                i += 1
        else:
            fixed_lines.append(line)
            i += 1
    
    # Write the fixed file
    with open("src/otm/cli.py", 'w') as f:
        f.writelines(fixed_lines)
    
    print("✅ Fixed indentation issues")
    
    # Test syntax
    try:
        import ast
        with open("src/otm/cli.py", 'r') as f:
            ast.parse(f.read())
        print("✅ CLI syntax is now valid")
        
        # Run a quick test
        print("🧪 Testing import...")
        import sys
        import os
        sys.path.insert(0, os.path.join(os.getcwd(), "src"))
        
        try:
            from otm.cli import cli
            print("✅ CLI imports successfully")
        except Exception as e:
            print(f"⚠️  Import issue: {e}")
            
        return True
        
    except SyntaxError as e:
        print(f"❌ Still has syntax error: {e}")
        print(f"   Line {e.lineno}: {e.text}")
        
        # Show problematic area
        with open("src/otm/cli.py", 'r') as f:
            lines = f.readlines()
        
        start = max(0, e.lineno - 5)
        end = min(len(lines), e.lineno + 5)
        
        print("\n🔍 Problematic area:")
        for i in range(start, end):
            marker = " -> " if i + 1 == e.lineno else "    "
            print(f"{marker}{i+1:2d}: {lines[i].rstrip()}")
        
        return False

if __name__ == "__main__":
    main()
