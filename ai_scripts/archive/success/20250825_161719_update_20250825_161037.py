#!/usr/bin/env python3
"""
Fixes the failing test `test_init_command` in `tests/test_cli.py`.

The test was failing because the `init` command is now interactive, but
the test was not providing any input. This script updates the test to
simulate a user pressing 'Enter' to accept the default directory, and
updates the assertions to match the new command output.
"""
import os
import re
import shutil
import subprocess

def fix_cli_test():
    """
    Replaces the outdated `test_init_command` with a version that handles
    the new interactive prompt.
    """
    file_to_patch = "tests/test_cli.py"
    backup_path = f"{file_to_patch}.ai_backup_test_fix"

    print(f"--- Fixing test in {file_to_patch} ---")

    # 1. Create a backup
    try:
        shutil.copy2(file_to_patch, backup_path)
        print(f"✅ Created backup: {backup_path}")
    except FileNotFoundError:
        print(f"❌ Error: {file_to_patch} not found. Aborting.")
        return

    # 2. Define the corrected test function
    corrected_test_function = """def test_init_command(tmp_path):
    runner = CliRunner()
    # The 'input' argument simulates the user pressing Enter at the prompt.
    result = runner.invoke(cli, ['init'], input='\\n')

    # Check for successful exit and correct output
    assert result.exit_code == 0, f"CLI command failed with output:\\n{result.output}"
    assert "✅ Created todo file at" in result.output

    # Verify the file was actually created in the mocked home directory
    assert os.path.exists(tmp_path / 'todo.txt')

    # Test running init again to ensure it reports the file exists
    result_rerun = runner.invoke(cli, ['init'], input='\\n')
    assert "already exists" in result_rerun.output"""

    # 3. Read original content and apply the fix
    try:
        with open(file_to_patch, 'r') as f:
            content = f.read()

        # Use regex to find and replace the whole function
        pattern = re.compile(r"def test_init_command\(.*?\):.*?(?=\n\n|\Z)", re.DOTALL)
        
        if not pattern.search(content):
            print("❌ Error: Could not find the test_init_command function to replace. Aborting.")
            return

        new_content = pattern.sub(corrected_test_function, content, 1)

        with open(file_to_patch, 'w') as f:
            f.write(new_content)

        print(f"✅ Successfully patched {file_to_patch}")

    except Exception as e:
        print(f"❌ An error occurred during patching: {e}")
        return

    # 4. Verify the fix by running the test suite again
    print("\n--- Verifying fix by running the full test suite ---")
    try:
        result = subprocess.run(
            ["pytest", "-xvs"],
            capture_output=True, text=True, check=True
        )
        print("✅✅✅ SUCCESS! All tests passed.")
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print("❌ Test verification failed. There may be another failing test.")
        print(e.stdout)
        print(e.stderr)

if __name__ == "__main__":
    fix_cli_test()
