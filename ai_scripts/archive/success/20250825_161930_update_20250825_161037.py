#!/usr/bin/env python3
"""
Fixes a SyntaxError in `tests/test_cli.py` by rewriting the
`test_init_command` with a simple, robust assertion.

This script abandons the complex f-string that caused previous
failures and uses a simple, single-line assertion that is not
prone to syntax errors. This should be the definitive fix.
"""
import os
import re
import shutil
import subprocess

def final_test_cli_fix():
    """
    Replaces the faulty `test_init_command` with a robust version that
    has a syntactically simple assertion.
    """
    file_to_patch = "tests/test_cli.py"
    backup_path = f"{file_to_patch}.ai_backup_final_test_fix"

    print(f"--- Applying simple, robust fix to {file_to_patch} ---")

    # 1. Create a backup
    try:
        shutil.copy2(file_to_patch, backup_path)
        print(f"✅ Created backup: {backup_path}")
    except FileNotFoundError:
        print(f"❌ Error: {file_to_patch} not found. Aborting.")
        return

    # 2. Define the corrected, simple test function
    corrected_test_function = """def test_init_command(tmp_path):
    runner = CliRunner()
    todo_file = tmp_path / "todo.txt"

    # Test non-interactively by providing the path argument
    result = runner.invoke(cli, ['init', str(todo_file)])

    # Use a simple, single-line assertion. Pytest will print the output on failure.
    assert result.exit_code == 0, result.output

    # Check for the expected success message
    assert "✅ Created todo file at" in result.output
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
            print("❌ Error: Could not find test_init_command to replace. Aborting.")
            # Restore from backup since we can't patch
            shutil.copy2(backup_path, file_to_patch)
            return

        new_content = pattern.sub(corrected_test_function, content, 1)

        with open(file_to_patch, 'w') as f:
            f.write(new_content)

        print(f"✅ Successfully patched {file_to_patch} with a robust test.")

    except Exception as e:
        print(f"❌ An error occurred during patching: {e}")
        return

    # 4. Verify the fix by running the test suite
    print("\n--- Verifying final fix by running the full test suite ---")
    try:
        result = subprocess.run(
            ["pytest", "-xvs"],
            capture_output=True, text=True, check=True
        )
        print("✅✅✅ SUCCESS! All tests were collected and are now passing.")
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print("❌ CRITICAL FAILURE: Test verification failed.")
        print("This indicates an error beyond the syntax issues.")
        print(e.stdout)
        print(e.stderr)

if __name__ == "__main__":
    final_test_cli_fix()#!/usr/bin/env python3
"""
AI Update Script - describe changes here
"""

import os

def main():
    # Your changes here
    pass

if __name__ == "__main__":
    main()
    os.system('pytest -xvs')
