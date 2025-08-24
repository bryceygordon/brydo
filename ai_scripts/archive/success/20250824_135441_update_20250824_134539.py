#!/usr/bin/env python3
"""
Overwrites `src/otm/filter.py` with its final, correct content.
This resolves the SyntaxError by replacing the corrupted file and
fully implements the TagFilter logic, including @private exclusion.
"""
import os
import subprocess
import textwrap

# --- Configuration ---
FILE_TO_MODIFY = "src/otm/filter.py"

FINAL_CONTENT = textwrap.dedent("""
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
            Filters a list of tasks based on a parent tag and its children,
            excluding any tasks marked as 'private'.

            Args:
                tasks: The list of tasks to filter.
                tag: The parent tag to filter by.

            Returns:
                A new list of tasks that match the parent tag or any of its children.
            \"\"\"
            child_tags = self.config.get(tag, [])
            allowed_tags = set([tag] + child_tags)
            
            # First, find all tasks that match the parent or child tags.
            matched_tasks = [
                task for task in tasks
                if task.tags and not set(task.tags).isdisjoint(allowed_tags)
            ]
            
            # Now, from that list, exclude any tasks that have the 'private' tag.
            return [
                task for task in matched_tasks
                if 'private' not in task.tags
            ]
""")

# --- Script Logic ---
def apply_changes():
    """Overwrites the file with the final correct content."""
    print(f"--- Overwriting {FILE_TO_MODIFY} ---")
    try:
        with open(FILE_TO_MODIFY, 'w', encoding='utf-8') as f:
            f.write(FINAL_CONTENT.strip() + os.linesep)
        print(f"Successfully overwrote {FILE_TO_MODIFY}")
        return True
    except Exception as e:
        print(f"Error overwriting file: {e}")
        return False

def run_tests():
    """Runs the pytest suite to confirm the tests now pass."""
    print("\n--- Running tests ---")
    result = subprocess.run(["pytest", "-xvs", "tests/test_display_system.py"], capture_output=True, text=True)
    
    print("--- Test Output ---")
    print(result.stdout)
    print(result.stderr)

    if "2 passed" in result.stdout and result.returncode == 0:
        print("\n✅ Success! All tag inheritance tests now pass.")
        return True
    else:
        print("\n❌ A test failed unexpectedly.")
        return False

if __name__ == "__main__":
    if apply_changes():
        run_tests()
