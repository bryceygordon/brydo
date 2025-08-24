#!/usr/bin/env python3
"""
Fixes the final failing test in tests/test_cli.py.

This script corrects the invocation of the 'done' command within
test_done_command, changing the incorrect '--file' option to a positional
argument. This aligns the test with the CLI's actual interface and resolves
the last remaining test failure.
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

def fix_last_cli_test_invocation(test_file_path="tests/test_cli.py"):
    """
    Corrects the Click CliRunner invocations in tests/test_cli.py.
    """
    print(f"Attempting final fix for test invocations in {test_file_path}...")
    backup_file(test_file_path)

    try:
        with open(test_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {test_file_path} not found.")
        return False

    # Incorrect lines to be replaced
    incorrect_process_line = "runner.invoke(cli, ['process', '--file', str(todo_file)])"
    incorrect_done_line = "result = runner.invoke(cli, ['done', '1', '--file', str(todo_file)])"
    
    # Corrected lines
    correct_process_line = "runner.invoke(cli, ['process', str(todo_file)])"
    correct_done_line = "result = runner.invoke(cli, ['done', '1', str(todo_file)])"

    replacements_made = 0
    if incorrect_process_line in content:
        content = content.replace(incorrect_process_line, correct_process_line)
        print("Corrected 'process' command invocation in test.")
        replacements_made += 1
        
    if incorrect_done_line in content:
        content = content.replace(incorrect_done_line, correct_done_line)
        print("Corrected 'done' command invocation in test.")
        replacements_made += 1

    if replacements_made == 0:
        print("Warning: Could not find the incorrect test invocation lines to replace.")
        return True # Assume it's already fixed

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
        
    success = fix_last_cli_test_invocation(test_file)
    
    if success:
        print("\nRunning tests to confirm the test suite is clean...")
        test_result_code = os.system("pytest -xvs")
        
        if test_result_code == 0:
            print("\n🎉 ALL TESTS PASSED! The test suite has been fully repaired!")
        else:
            print("\n❌ Tests still failed. Please review the output.")
    else:
        print("\nPatch script failed. Tests were not run.")

if __name__ == "__main__":
    main()
