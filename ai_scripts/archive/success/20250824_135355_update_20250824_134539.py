#!/usr/bin/env python3
"""
Updates the `TagFilter` class to exclude tasks marked as `@private`.

This script modifies the `filter` method in `src/otm/filter.py` to make
the new `test_private_tagged_children_are_excluded` test pass.
"""
import os
import subprocess
import textwrap
import re

# --- Configuration ---
FILE_TO_MODIFY = "src/otm/filter.py"

# --- Script Logic ---
def apply_changes():
    """Applies the defined changes to the file."""
    print(f"--- Processing {FILE_TO_MODIFY} ---")
    
    try:
        with open(FILE_TO_MODIFY, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {FILE_TO_MODIFY} not found. Skipping.")
        return False

    # The full, correct implementation of the `filter` method including the private check.
    new_method_text = textwrap.dedent("""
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

    # This regex finds the entire existing `filter` method.
    pattern = re.compile(r"def filter\(self,.*?-> List\[Task\]:\n(?:.|\n)*?\]", re.MULTILINE)

    if pattern.search(content):
        # Indent the new method to match the class indentation (4 spaces)
        indented_new_method = textwrap.indent(new_method_text, '    ')
        new_content = pattern.sub(indented_new_method, content)
        
        with open(FILE_TO_MODIFY, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Successfully updated the filter method in {FILE_TO_MODIFY}")
        return True
    else:
        print(f"Error: Could not find the `filter` method to replace.")
        return False

def run_tests():
    """Runs the pytest suite to confirm all tests now pass."""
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
    # Add imports required for the new method text to be valid standalone
    from typing import List
    from otm.task import Task
    
    if apply_changes():
        run_tests()
