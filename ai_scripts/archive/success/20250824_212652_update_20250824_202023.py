#!/usr/bin/env python3
"""
Fixes the final failing tests in tests/test_query_engine.py.

The tests were failing because of an issue with click's path validation in a
testing environment. This script makes the tests more robust by explicitly
passing the path to the temporary todo.txt file in every CLI command
invocation, satisfying the validator and fixing the remaining errors.
"""
import os
import re
import shutil

def backup_file(filepath):
    """Create a backup of a file."""
    if not os.path.exists(filepath):
        return
    backup_path = f"{filepath}.bak"
    shutil.copy2(filepath, backup_path)
    print(f"Created backup at {backup_path}")

def fix_query_engine_tests(test_file_path="tests/test_query_engine.py"):
    """
    Corrects the CliRunner invocations in the query engine tests.
    """
    print(f"Attempting to fix query engine CLI tests in {test_file_path}...")
    backup_file(test_file_path)

    try:
        with open(test_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {test_file_path} not found.")
        return False

    # This regex finds runner.invoke calls for the 'query' command that
    # are missing the final filepath argument, and adds it.
    # It looks for an invocation that ends before the closing parenthesis.
    # For example: runner.invoke(cli, ['query', '--list'])
    # Becomes:     runner.invoke(cli, ['query', '--list', str(todo_file)])
    pattern = re.compile(r"(runner\.invoke\(cli, \['query'[^\]]+\])\)")
    
    # The replacement function adds the missing argument
    def add_filepath_arg(match):
        # The first group contains the part of the call we want to keep
        invocation = match.group(1)
        # Check if filepath argument is already present
        if 'str(todo_file)' in invocation:
            return match.group(0) # Return the original string if already fixed
        return f"{invocation}, str(todo_file)])"

    new_content, replacements = pattern.subn(add_filepath_arg, content)

    if replacements == 0:
        print("Warning: Could not find any query invocations to fix. The file might already be correct.")
        return True

    print(f"Corrected {replacements} query command invocation(s) in the test file.")

    try:
        with open(test_file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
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
        
    success = fix_query_engine_tests(test_file)
    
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
