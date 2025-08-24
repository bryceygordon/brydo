#!/usr/bin/env python3
"""
Creates the `src/otm/filter.py` file and a skeleton `TagFilter` class.

This is the first step to making the failing test in
`tests/test_display_system.py` pass. It resolves the initial
`ModuleNotFoundError`.
"""
import os
import subprocess
import textwrap
from typing import List, Dict
from otm.task import Task

# --- Configuration ---
NEW_FILE_PATH = "src/otm/filter.py"

NEW_FILE_CONTENT = textwrap.dedent("""
    from typing import List, Dict
    from otm.task import Task

    class TagFilter:
        \"\"\"
        Implements tag inheritance for filtering.
        \"\"\"

        def __init__(self, inheritance_config: Dict[str, List[str]]):
            \"\"\"
            Initializes the filter with the tag hierarchy.

            Args:
                inheritance_config: A dict where keys are parent tags and
                                    values are lists of child tags.
            \"\"\"
            self.config = inheritance_config

        def filter(self, tasks: List[Task], tag: str) -> List[Task]:
            \"\"\"
            Filters a list of tasks based on a parent tag and its children.

            Args:
                tasks: The list of tasks to filter.
                tag: The parent tag to filter by.

            Returns:
                A new list of tasks that match the parent tag or any of its children.
            \"\"\"
            # For now, return an empty list to get past the import errors.
            # The next step will be to implement the actual filtering logic.
            return []

""")

# --- Script Logic ---
def create_file():
    """Creates the new filter file with the specified content."""
    if os.path.exists(NEW_FILE_PATH):
        print(f"Warning: File {NEW_FILE_PATH} already exists. Overwriting.")
    
    print(f"--- Creating {NEW_FILE_PATH} ---")
    try:
        # Ensure the src/otm directory exists
        os.makedirs(os.path.dirname(NEW_FILE_PATH), exist_ok=True)
        with open(NEW_FILE_PATH, 'w', encoding='utf-8') as f:
            f.write(NEW_FILE_CONTENT.strip() + os.linesep)
        print(f"Successfully created {NEW_FILE_PATH}")
        return True
    except Exception as e:
        print(f"Error creating file: {e}")
        return False

def run_tests():
    """Runs the pytest suite to confirm the failure mode has changed."""
    print("\n--- Running tests ---")
    result = subprocess.run(["pytest", "-xvs"], capture_output=True, text=True)
    
    print("--- Test Output ---")
    print(result.stdout)
    print(result.stderr)

    if "AssertionError" in result.stdout:
        print("\n✅ Success! The test now fails with an AssertionError, as expected.")
        return True
    elif result.returncode == 0:
        print("\n🤔 Warning: Tests passed unexpectedly. Please review.")
        return True
    else:
        print("\n❌ Warning: The test failed with an unexpected error.")
        return False

if __name__ == "__main__":
    if create_file():
        run_tests()
