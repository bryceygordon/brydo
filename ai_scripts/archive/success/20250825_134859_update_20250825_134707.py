#!/usr/bin/env python3
"""
Final fix for CLI indentation issues.
"""

def main():
    """Fix all indentation issues in CLI."""
    
    print("🔧 Final indentation fix...")
    
    # Read CLI file
    with open("src/otm/cli.py", 'r') as f:
        lines = f.readlines()
    
    # Find and fix all try/except blocks with wrong indentation
    fixed_lines = []
    i = 0
    
    while i < len(lines):
        line = lines[i]
        
        # Look for try: statements
        if line.strip() == 'try:':
            # Check indentation level of try:
            try_indent = len(line) - len(line.lstrip())
            expected_content_indent = try_indent + 4
            
            fixed_lines.append(line)
            i += 1
            
            # Fix all lines until we hit except/finally/another def
            while i < len(lines):
                next_line = lines[i]
                
                # Stop at except/finally/def
                if (next_line.strip().startswith('except ') or 
                    next_line.strip().startswith('finally:') or
                    next_line.strip().startswith('def ') or
                    (next_line.startswith('@') and i + 1 < len(lines) and 
                     lines[i + 1].strip().startswith('def '))):
                    break
                
                # Skip empty lines
                if next_line.strip() == '':
                    fixed_lines.append(next_line)
                    i += 1
                    continue
                
                # Fix indentation for content inside try block
                content_indent = len(next_line) - len(next_line.lstrip())
                if content_indent < expected_content_indent and next_line.strip():
                    # Fix the indentation
                    fixed_line = ' ' * expected_content_indent + next_line.lstrip()
                    fixed_lines.append(fixed_line)
                    print(f"🔧 Fixed indentation on line {i+1}: {next_line.strip()}")
                else:
                    fixed_lines.append(next_line)
                
                i += 1
        else:
            fixed_lines.append(line)
            i += 1
    
    # Write fixed file
    with open("src/otm/cli.py", 'w') as f:
        f.writelines(fixed_lines)
    
    # Verify syntax
    try:
        import ast
        with open("src/otm/cli.py", 'r') as f:
            ast.parse(f.read())
        print("✅ CLI syntax is now valid!")
        return True
    except SyntaxError as e:
        print(f"❌ Still has syntax error: {e}")
        print(f"   Line {e.lineno}: {e.text}")
        
        # Show the problematic area
        with open("src/otm/cli.py", 'r') as f:
            lines = f.readlines()
        
        start = max(0, e.lineno - 3)
        end = min(len(lines), e.lineno + 3)
        
        print("\n🔍 Problematic area:")
        for i in range(start, end):
            marker = " -> " if i + 1 == e.lineno else "    "
            print(f"{marker}{i+1:3d}: {lines[i].rstrip()}")
        
        return False

if __name__ == "__main__":
    main()
