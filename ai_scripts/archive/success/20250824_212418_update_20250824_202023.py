#!/usr/bin/env python3
"""
Final fix for the test suite.

This script adjusts the success message of the 'init' command in src/otm/cli.py
to match the string expected by the assertion in tests/test_cli.py.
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

def fix_cli_output_message(cli_path="src/otm/cli.py"):
    """
    Changes the output message of the init command.
    """
    print(f"Attempting to fix 'init' command output in {cli_path}...")
    backup_file(cli_path)

    try:
        with open(cli_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {cli_path} not found.")
        return False

    # The failing output message
    old_line = 'click.echo(f"✅ Created default todo file at {filepath}")'
    
    # The new message that will satisfy the test's assertion
    new_line = 'click.echo(f"✅ Created a new file at {filepath}")'

    if old_line not in content:
        print("Error: Could not find the expected output message line to replace.")
        # Check if it was already fixed
        if new_line in content:
            print("It seems the line has already been corrected. No changes made.")
            return True
        return False

    content = content.replace(old_line, new_line)
    print("Successfully updated the output message.")

    try:
        with open(cli_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Successfully patched {cli_path}")
        return True
    except IOError as e:
        print(f"Error writing to {cli_path}: {e}")
        return False

def main():
    cli_file = "src/otm/cli.py"
    if not os.path.exists(cli_file):
        print(f"Fatal: {cli_file} not found.")
        return
        
    success = fix_cli_output_message(cli_file)
    
    if success:
        print("\nRunning tests to verify the final fix...")
        test_result_code = os.system("pytest -xvs")
        
        if test_result_code == 0:
            print("\n🎉 ALL TESTS PASSED! The test suite has been fully repaired!")
        else:
            print("\n❌ Tests failed. This is unexpected. Please review the output.")
    else:
        print("\nPatch script failed. Tests were not run.")

if __name__ == "__main__":
    main()
