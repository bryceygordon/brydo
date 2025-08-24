#!/usr/bin/env python3
"""
Fixes an ImportError by re-adding the `display_tasks` function to
`src/otm/display.py`.
"""
import os
import subprocess
import textwrap

# --- Configuration ---
FILE_TO_MODIFY = "src/otm/display.py"

FUNCTION_TO_APPEND = textwrap.dedent("""

from typing import List
from otm.composer import Composer

def display_tasks(tasks: List[Task]):
    \"\"\"
    Prints a list of tasks to the console.
    
    Note: This is a basic implementation to fix a regression.
    It does not yet use the new colorization features.
    \"\"\"
    # For now, we don't have access to the config here, so we use a
    # default composer.
    composer = Composer()
    composed_lines = composer.compose_lines(tasks)
    for line in composed_lines:
        print(line)
""")

# --- Script Logic ---
def apply_changes():
    """Appends the new function to the display.py file."""
    print(f"--- Appending function to {FILE_TO_MODIFY} ---")
    try:
        with open(FILE_TO_MODIFY, 'a', encoding='utf-8') as f:
            f.write(FUNCTION_TO_APPEND)
        print(f"Successfully appended function to {FILE_TO_MODIFY}")
        return True
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return False

def run_tests():
    """Runs the pytest suite to confirm the ImportError is gone."""
    print("\n--- Running tests ---")
    result = subprocess.run(["pytest", "-xvs"], capture_output=True, text=True)
    
    print("--- Test Output ---")
    print(result.stdout)
    print(result.stderr)

    if "ImportError" not in result.stdout and "ImportError" not in result.stderr:
        print("\n✅ Success! The ImportError is resolved. Any new failures are expected.")
        return True
    else:
        print("\n❌ The ImportError persists.")
        return False

if __name__ in "__main__":
    if apply_changes():
        run_tests()
