#!/usr/bin/env python3
"""
Fixes an AttributeError in `tests/test_composer.py` by correcting a
method call from `_compose_line` to `compose_line`.
"""
import os
import subprocess
import textwrap

# --- Configuration ---
FILE_TO_MODIFY = "tests/test_composer.py"

# --- Script Logic ---
def apply_changes():
    """Corrects the method call in the test file."""
    print(f"--- Processing {FILE_TO_MODIFY} ---")
    try:
        with open(FILE_TO_MODIFY, 'r') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {FILE_TO_MODIFY} not found.")
        return False

    old_call = "composer._compose_line(task)"
    new_call = "composer.compose_line(task)"

    if old_call in content:
        new_content = content.replace(old_call, new_call)
        with open(FILE_TO_MODIFY, 'w') as f:
            f.write(new_content)
        print(f"Successfully corrected method call in {FILE_TO_MODIFY}")
        return True
    else:
        print(f"Warning: Could not find '{old_call}' to replace.")
        return False

def run_tests():
    """Runs the full pytest suite."""
    print("\n--- Running tests ---")
    result = subprocess.run(["pytest", "-xvs"], capture_output=True, text=True)
    
    print("--- Test Output ---")
    print(result.stdout)
    print(result.stderr)

    if result.returncode == 0:
        print("\n✅ Success! All tests are now passing.")
        return True
    else:
        print("\n- An expected test failure may have occurred, or there is another issue.")
        return False

if __name__ == "__main__":
    if apply_changes():
        run_tests()
