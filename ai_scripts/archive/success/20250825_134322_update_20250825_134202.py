#!/usr/bin/env python3
"""
Fix the specific indentation issue with the try block.
"""

def main():
    """Fix the try block indentation."""
    
    print("🔧 Fixing try block indentation...")
    
    # Read the CLI file
    with open("src/otm/cli.py", 'r') as f:
        content = f.read()
    
    # The problem is clear from the output:
    # Line 74:         try:
    # Line 75:         process_tasks(filepath, backup=backup, archive_path=archive_path)
    # Line 77:     except Exception as e:
    
    # The try block content needs to be indented MORE than the try: line
    # And the except needs to line up with the try
    
    # Fix the specific problematic section
    problematic_section = """        try:
        process_tasks(filepath, backup=backup, archive_path=archive_path)
        click.echo("✅ Tasks processed successfully!")
    except Exception as e:"""
    
    correct_section = """    try:
        process_tasks(filepath, backup=backup, archive_path=archive_path)
        click.echo("✅ Tasks processed successfully!")
    except Exception as e:"""
    
    if problematic_section in content:
        content = content.replace(problematic_section, correct_section)
        print("✅ Fixed the try/except block indentation")
    else:
        print("⚠️  Specific pattern not found, trying alternative fix...")
        
        # Alternative: Fix line by line around the problematic area
        lines = content.split('\n')
        
        for i, line in enumerate(lines):
            # Look for the problematic try: line
            if line.strip() == 'try:' and i > 0 and 'filepath = get_default_todo_path()' in lines[i-1]:
                # This is the problematic try block
                print(f"🔧 Fixing try block at line {i+1}")
                
                # Fix the try line indentation (should be 4 spaces from function start)
                lines[i] = '    try:'
                
                # Fix the next few lines to be properly indented inside try
                j = i + 1
                while j < len(lines) and lines[j].strip() != '' and not lines[j].strip().startswith('except'):
                    if lines[j].strip().startswith('process_tasks') or lines[j].strip().startswith('click.echo'):
                        lines[j] = '        ' + lines[j].strip()
                    j += 1
                
                # Fix the except line
                if j < len(lines) and 'except Exception as e:' in lines[j]:
                    lines[j] = '    except Exception as e:'
                    
                    # Fix the lines inside except
                    k = j + 1
                    while k < len(lines) and lines[k].strip() != '' and not lines[k].startswith('@') and not lines[k].startswith('def '):
                        if lines[k].strip().startswith('click.echo') or lines[k].strip().startswith('sys.exit'):
                            lines[k] = '        ' + lines[k].strip()
                        k += 1
                
                break
        
        content = '\n'.join(lines)
    
    # Write the fixed content
    with open("src/otm/cli.py", 'w') as f:
        f.write(content)
    
    # Test the syntax
    try:
        import ast
        ast.parse(content)
        print("✅ CLI syntax is now valid!")
        return True
    except SyntaxError as e:
        print(f"❌ Still has syntax error: {e}")
        return False

if __name__ == "__main__":
    main()
