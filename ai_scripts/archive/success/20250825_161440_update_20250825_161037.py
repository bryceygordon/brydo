#!/usr/bin/env python3
"""
Fixes the final SyntaxError in `src/otm/cli.py` by correcting the
docstring on the `list` function.

This is a targeted fix for the error caused by the previous script.
"""
import os
import re
import shutil
import subprocess

def final_cli_syntax_fix():
    """
    Performs a simple string replacement to fix the `list` function's
    docstring in src/otm/cli.py.
    """
    file_to_patch = "src/otm/cli.py"
    backup_path = f"{file_to_patch}.ai_backup_final_fix"

    print(f"--- Applying final syntax fix to {file_to_patch} ---")

    # 1. Create a backup
    try:
        shutil.copy2(file_to_patch, backup_path)
        print(f"✅ Created backup: {backup_path}")
    except FileNotFoundError:
        print(f"❌ Error: {file_to_patch} not found. Aborting.")
        return

    # 2. Read the faulty file content
    with open(file_to_patch, 'r') as f:
        content = f.read()

    # 3. Define the exact faulty string and its correction
    # The previous script left this invalid docstring behind.
    faulty_docstring = '    \\"\\"\\"List all tasks.\\"\\"\\"'
    corrected_docstring = '    """List all tasks."""'
    
    # 4. Perform the replacement
    if faulty_docstring not in content:
        print("⚠️ Warning: Faulty docstring not found. The file may already be fixed.")
    else:
        content = content.replace(faulty_docstring, corrected_docstring)
        print("✅ Corrected the `list` function docstring.")

    # 5. Write the corrected content back to the file
    with open(file_to_patch, 'w') as f:
        f.write(content)
    print(f"✅ Successfully wrote the final fix to {file_to_patch}")

    # 6. Verify the fix by running the tests
    print("\n--- Verifying final fix by running the full test suite ---")
    try:
        result = subprocess.run(
            ["pytest", "-xvs"],
            capture_output=True, text=True, check=True
        )
        print("✅✅✅ SUCCESS! All tests were collected and passed.")
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print("❌ CRITICAL ERROR: Test verification failed again.")
        print("The error is more complex than anticipated.")
        print(e.stdout)
        print(e.stderr)

if __name__ == "__main__":
    final_cli_syntax_fix()
