#!/usr/bin/env python3
"""
Fixes the SyntaxError in tests/test_query_engine.py.

My previous script used a faulty regex that broke the test file's syntax.
This script uses a much simpler and safer line-by-line replacement method to
correct the broken 'runner.invoke' calls, which will resolve the SyntaxError
and allow the full test suite to pass.
"""
import os
import shutil

def backup_file(filepath):
    """Create a backup of a file."""
    if not os.path.exists(filepath):
        return
    backup_path = f"{filepath}.bak"
    shutil.copy2(filepath, backup_path)
    print(f"Created backup at {backup_path}")

def fix_syntax_error_in_test(test_file_path="tests/test_query_engine.py"):
    """
    Corrects the broken CliRunner invocations that cause a SyntaxError.
    """
    print(f"Attempting to fix SyntaxError in {test_file_path}...")
    backup_file(test_file_path)

    try:
        with open(test_file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"Error: {test_file_path} not found.")
        return False

    new_lines = []
    fixes_made = 0
    for line in lines:
        stripped_line = line.strip()
        # Find broken lines: they contain the invoke call but are missing the argument
        if "runner.invoke(cli, ['query'" in stripped_line and "str(todo_file)" not in stripped_line:
            # This is a safe replacement for: ...])
            # It changes it to: ..., str(todo_file)])
            if stripped_line.endswith("])"):
                corrected_line = line.rstrip().replace("])", ", str(todo_file)])") + "\n"
                new_lines.append(corrected_line)
                fixes_made += 1
            else:
                 # This handles lines that were broken differently by the bad regex
                corrected_line = line.rstrip().replace("'], str(todo_file)])", "', str(todo_file)])")
                new_lines.append(corrected_line)
                fixes_made += 1
        else:
            new_lines.append(line)

    if fixes_made == 0:
        print("Warning: No lines appeared to need fixing. The file might already be correct.")
        return True

    print(f"Corrected {fixes_made} line(s) with syntax errors.")

    try:
        with open(test_file_path, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)
        print(f"Successfully patched {test_file_path}")
        return True
    except IOError as e:
        print(f"Error writing to {test_file_path}: {e}")
        return False

def main():
    test_file = "tests/test_query_engine.py"
    if not os.path.exists(test_file):
        print(f"Fatal: {test_file} not found.")
        return
        
    success = fix_syntax_error_in_test(test_file)
    
    if success:
        print("\nRunning tests to confirm the test suite is clean...")
        test_result_code = os.system("pytest -xvs")
        
        if test_result_code == 0:
            print("\n🎉 ALL TESTS PASSED! The test suite has been fully repaired!")
        else:
            print("\n❌ Tests still failed. This is unexpected. Please review the output.")
    else:
        print("\nPatch script failed. Tests were not run.")

if __name__ == "__main__":
    main()
