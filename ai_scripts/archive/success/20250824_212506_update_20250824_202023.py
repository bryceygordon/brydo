#!/usr/bin/env python3
"""
Fixes tests/test_cli.py by correcting the invocation of the 'process' command.

The test was calling 'process --file <path>', but the command expects the path
as a positional argument ('process <path>'). This script updates the test to
call the command correctly, aligning it with the CLI's consistent design.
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

def fix_cli_test_invocation(test_file_path="tests/test_cli.py"):
    """
    Corrects the Click CliRunner invocation in the specified test file.
    """
    print(f"Attempting to fix test invocation in {test_file_path}...")
    backup_file(test_file_path)

    try:
        with open(test_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {test_file_path} not found.")
        return False

    # The incorrect invocation using a '--file' option
    old_line = "result = runner.invoke(cli, ['process', '--file', str(todo_file)])"
    
    # The correct invocation using a positional argument
    new_line = "result = runner.invoke(cli, ['process', str(todo_file)])"

    if old_line not in content:
        print("Error: Could not find the incorrect test invocation line to replace.")
        if new_line in content:
            print("It seems the line has already been corrected. No changes made.")
            return True
        return False

    content = content.replace(old_line, new_line)
    print("Successfully corrected the test invocation.")

    try:
        with open(test_file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Successfully patched {test_file_path}")
        return True
    except IOError as e:
        print(f"Error writing to {test_file_path}: {e}")
        return False

def main():
    test_file = "tests/test_cli.py"
    if not os.path.exists(test_file):
        print(f"Fatal: {test_file} not found.")
        return
        
    success = fix_cli_test_invocation(test_file)
    
    if success:
        print("\nRunning tests to verify the final, final fix...")
        test_result_code = os.system("pytest -xvs")
        
        if test_result_code == 0:
            print("\n🎉 ALL TESTS PASSED! The test suite has been fully repaired!")
        else:
            print("\n❌ Tests failed. This is unexpected. Please review the output.")
    else:
        print("\nPatch script failed. Tests were not run.")

if __name__ == "__main__":
    main()
