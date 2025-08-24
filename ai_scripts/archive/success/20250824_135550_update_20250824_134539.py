#!/usr/bin/env python3
"""
Creates `src/otm/display.py` and a skeleton `ColorizedDisplay` class
to resolve the ImportError in the test suite.
"""
import os
import subprocess
import textwrap

# --- Configuration ---
FILE_TO_CREATE = "src/otm/display.py"

FILE_CONTENT = textwrap.dedent("""
    from typing import Dict
    from otm.task import Task

    class ColorizedDisplay:
        \"\"\"Handles color output for tasks based on configuration.\"\"\"

        def __init__(self, color_config: Dict):
            self.config = color_config

        def colorize_task(self, task: Task) -> str:
            \"\"\"
            Applies ANSI color codes to a task's description based on its tags.
            \"\"\"
            # Placeholder: Return the raw description for now.
            return task.description
""")

# --- Script Logic ---
def apply_changes():
    """Creates the new file with the placeholder class."""
    print(f"--- Creating {FILE_TO_CREATE} ---")
    try:
        with open(FILE_TO_CREATE, 'w', encoding='utf-8') as f:
            f.write(FILE_CONTENT.strip() + os.linesep)
        print(f"Successfully created {FILE_TO_CREATE}")
        return True
    except Exception as e:
        print(f"Error creating file: {e}")
        return False

def run_tests():
    """Runs the pytest suite to confirm the failure mode has changed."""
    print("\n--- Running tests ---")
    result = subprocess.run(["pytest", "-xvs", "tests/test_display_system.py"], capture_output=True, text=True)
    
    print("--- Test Output ---")
    print(result.stdout)
    print(result.stderr)

    if "AssertionError" in result.stdout:
        print("\n✅ Success! The test now fails with an AssertionError as expected.")
        return True
    else:
        print("\n❌ The test did not fail with an AssertionError. Please review.")
        return False

if __name__ == "__main__":
    if apply_changes():
        run_tests()
