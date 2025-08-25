#!/usr/bin/env python3
"""
Fixes a SyntaxError in `tests/test_cli.py` by rewriting the
`test_init_command` to be non-interactive.

The previous approach of simulating stdin with `input='\\n'` was fragile
and created a syntax error. This version tests the `init` command by
passing a file path directly, which is a more robust method for
automated testing.
"""
import os
import re
import shutil
import subprocess

def fix_cli_test_non_interactive():
    """
    Replaces the faulty `test_init_command` with a robust,
    non-interactive version.
    """
    file_to_patch = "tests/test_cli.py"
    backup_path = f"{file_to_patch}.ai_backup_non_interactive"

    print(f"--- Rewriting test in {file_to_patch} to be non-interactive ---")

    # 1. Create a backup
    try:
        shutil.copy2(file_to_patch, backup_path)
        print(f"✅ Created backup: {backup_path}")
    except FileNotFoundError:
        print(f"❌ Error: {file_to_patch} not found. Aborting.")
        return

    # 2. Define the corrected, non-interactive test function
    corrected_test_function = """def test_init_command(tmp_path):
    runner = CliRunner()
    todo_file = tmp_path / "todo.txt"

    # Test non-interactively by providing the path argument
    result = runner.invoke(cli, ['init', str(todo_file)])

    # Check for successful exit and correct output
    assert result.exit_code == 0, f"CLI command failed with output:\\n{result.output}"
    assert f"✅ Created todo file at {str(todo_file)}" in result.output

    # Verify the file was actually created
    assert todo_file.exists()

    # Test running init again to ensure it reports the file exists
    result_rerun = runner.invoke(cli, ['init', str(todo_file)])
    assert "already exists" in result_rerun.output"""

    # 3. Read original content and apply the fix
    try:
        with open(file_to_patch, 'r') as f:
            content = f.read()

        # Use regex to find and replace the whole function
        pattern = re.compile(r"def test_init_command\(.*?\):.*?(?=\n\ndef|\Z)", re.DOTALL)
        
        if not pattern.search(content):
            print("❌ Error: Could not find the test_init_command function to replace. Aborting.")
            return

        new_content = pattern.sub(corrected_test_function, content, 1)

        with open(file_to_patch, 'w') as f:
            f.write(new_content)

        print(f"✅ Successfully patched {file_to_patch} with a non-interactive test.")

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
    fix_cli_test_non_interactive()
