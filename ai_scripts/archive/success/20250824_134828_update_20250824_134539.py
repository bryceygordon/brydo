#!/usr/bin/env python3
"""
Robustly implements the tag inheritance logic in the `TagFilter` class
using a regular expression to ensure the replacement succeeds.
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

    # The full, correct implementation of the `filter` method.
    new_method_text = textwrap.dedent("""
        def filter(self, tasks: List[Task], tag: str) -> List[Task]:
            \"\"\"
            Filters a list of tasks based on a parent tag and its children.

            Args:
                tasks: The list of tasks to filter.
                tag: The parent tag to filter by.

            Returns:
                A new list of tasks that match the parent tag or any of its children.
            \"\"\"
            # Get the list of child tags for the given parent tag.
            child_tags = self.config.get(tag, [])
            
            # Create a set of all valid tags (parent + children) for efficient lookup.
            allowed_tags = set([tag] + child_tags)
            
            # Return a new list of tasks where at least one of the task's tags
            # is present in our set of allowed tags.
            return [
                task for task in tasks
                if task.tags and not set(task.tags).isdisjoint(allowed_tags)
            ]
    """)

    # Use a regex to find the entire `filter` method and replace it.
    # This is robust against whitespace and docstring/comment variations.
    # It matches from "def filter" to the end of the function body.
    pattern = re.compile(r"def filter\(self,.*?-> List\[Task\]:\n(?:.|\n)*?return \[\]", re.MULTILINE)

    if pattern.search(content):
        # Indent the new method to match the class indentation (4 spaces)
        indented_new_method = textwrap.indent(new_method_text, '    ')
        new_content = pattern.sub(indented_new_method, content)
        
        with open(FILE_TO_MODIFY, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Successfully implemented the filter method in {FILE_TO_MODIFY}")
        return True
    else:
        print(f"Error: Could not find the placeholder `filter` method to replace.")
        return False

def run_tests():
    """Runs the pytest suite to confirm the test now passes."""
    print("\n--- Running tests ---")
    result = subprocess.run(["pytest", "-xvs", "tests/test_display_system.py"], capture_output=True, text=True)
    
    print("--- Test Output ---")
    print(result.stdout)
    print(result.stderr)

    if "1 passed" in result.stdout and result.returncode == 0:
        print("\n✅ Success! The tag inheritance test now passes.")
        return True
    else:
        print("\n❌ The test failed unexpectedly.")
        return False

if __name__ == "__main__":
    # Add imports required for the new method text to be valid standalone
    from typing import List, Dict
    from otm.task import Task
    
    if apply_changes():
        run_tests()
