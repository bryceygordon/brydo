#!/usr/bin/env python3
"""
Fixes the `test_init_command` in `tests/test_cli.py` by using the
correct `--path` option to invoke the `init` command.

This is the definitive fix for the 'Got unexpected extra argument' error.
"""
import os
import re
import shutil
import subprocess

def fix_final_cli_test_error():
    """
    Replaces the faulty test invocation with the correct version that uses
    the --path option.
    """
    file_to_patch = "tests/test_cli.py"
    backup_path = f"{file_to_patch}.ai_backup_final_invoke_fix"

    print(f"--- Applying final invocation fix to {file_to_patch} ---")

    # 1. Create a backup
    try:
        shutil.copy2(file_to_patch, backup_path)
        print(f"✅ Created backup: {backup_path}")
    except FileNotFoundError:
        print(f"❌ Error: {file_to_patch} not found. Aborting.")
        return

    # 2. Define the corrected test function
    # This version uses the correct `--path` option and has a more precise assertion.
    corrected_test_function = """def test_init_command(tmp_path):
    runner = CliRunner()
    todo_file = tmp_path / "todo.txt"

    # Test non-interactively by providing the correct --path option
    result = runner.invoke(cli, ['init', '--path', str(todo_file)])

    # Use a simple, single-line assertion. Pytest will print the output on failure.
    assert result.exit_code == 0, result.output

    # Check for the expected success message with the full path
    assert f"✅ Created todo file at {str(todo_file)}" in result.output
    assert todo_file.exists()

    # Test running init again to ensure it reports the file exists
    result_rerun = runner.invoke(cli, ['init', '--path', str(todo_file)])
    assert "already exists" in result_rerun.output"""

    # 3. Read original content and apply the fix
    try:
        with open(file_to_patch, 'r') as f:
            content = f.read()

        # Replace the entire function to ensure correctness
        pattern = re.compile(r"def test_init_command\(.*?\):.*?(?=\n\ndef|\Z)", re.DOTALL)

        if not pattern.search(content):
            print("❌ Error: Could not find test_init_command to replace.")
            return

        new_content = pattern.sub(corrected_test_function, content, 1)

        with open(file_to_patch, 'w') as f:
            f.write(new_content)

        print(f"✅ Successfully patched {file_to_patch} with correct command invocation.")

    except Exception as e:
        print(f"❌ An error occurred during patching: {e}")
        return

    # 4. Verify the fix by running the full test suite
    print("\n--- Verifying final fix by running the full test suite ---")
    try:
        result = subprocess.run(
            ["pytest", "-xvs"],
            capture_output=True, text=True, check=True
        )
        print("✅✅✅ ALL TESTS PASSED! ✅✅✅")
        print("The project is now fully operational and tested.")
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print("❌ CRITICAL FAILURE: Test verification failed.")
        print("This indicates an unexpected error.")
        print(e.stdout)
        print(e.stderr)

if __name__ == "__main__":
    fix_final_cli_test_error()
