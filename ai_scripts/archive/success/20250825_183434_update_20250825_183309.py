#!/usr/bin/env python3
"""
A reliable script to overwrite a target file with known-good content
from a text file, avoiding any python string escaping issues.
"""
import os
import shutil
import subprocess

def reliable_overwrite_and_test():
    """
    Overwrites the test file with corrected content and runs pytest.
    """
    source_content_file = "corrected_test_code.txt"
    target_python_file = "tests/test_cli.py"
    backup_path = f"{target_python_file}.backup_final"

    print(f"--- Running reliable fix for {target_python_file} ---")

    # 1. Check if the source content file exists
    if not os.path.exists(source_content_file):
        print(f"❌ Error: `{source_content_file}` not found. Please create it before running.")
        return

    # 2. Create a backup of the target file
    try:
        shutil.copy2(target_python_file, backup_path)
        print(f"✅ Created backup: {backup_path}")
    except FileNotFoundError:
        print(f"❌ Error: {target_python_file} not found. Aborting.")
        return

    # 3. Read the known-good content and overwrite the target file
    try:
        with open(source_content_file, 'r', encoding='utf-8') as f_source:
            corrected_content = f_source.read()
        
        with open(target_python_file, 'w', encoding='utf-8') as f_target:
            f_target.write(corrected_content)

        print(f"✅ Successfully overwrote {target_python_file} with corrected content.")
    except Exception as e:
        print(f"❌ An error occurred during file operations: {e}")
        return

    # 4. Verify the fix by running the test suite
    print("\n--- Verifying the fix by running the full test suite ---")
    try:
        result = subprocess.run(
            ["pytest", "-xvs"],
            capture_output=True, text=True, check=True
        )
        print("\n✅✅✅ SUCCESS! All tests passed. The project is fixed. ✅✅✅")
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print("\n❌ CRITICAL FAILURE: Tests still failed.")
        print(e.stdout)
        print(e.stderr)

if __name__ == "__main__":
    reliable_overwrite_and_test()
