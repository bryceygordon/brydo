#!/usr/bin/env python3
"""
Implements the tag inheritance logic in the `TagFilter` class.

This script updates the `filter` method in `src/otm/filter.py`
to correctly identify and return tasks that match a parent tag or any of
its configured children, making the test pass.
"""
import os
import subprocess
import textwrap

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

    old_method_block = textwrap.dedent("""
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

    new_method_block = textwrap.dedent("""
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
                if not set(task.tags).isdisjoint(allowed_tags)
            ]
    """)

    # Perform the replacement
    if old_method_block in content:
        new_content = content.replace(old_method_block, new_method_block)
        with open(FILE_TO_MODIFY, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Successfully implemented the filter method in {FILE_TO_MODIFY}")
        return True
    else:
        print(f"Error: Placeholder filter method not found in {FILE_TO_MODIFY}.")
        return False

def run_tests():
    """Runs the pytest suite to confirm the test now passes."""
    print("\n--- Running tests ---")
    # We only need to run the new test file
    result = subprocess.run(["pytest", "-xvs", "tests/test_display_system.py"], capture_output=True, text=True)
    
    print("--- Test Output ---")
    print(result.stdout)
    print(result.stderr)

    if "1 passed" in result.stdout:
        print("\n✅ Success! The tag inheritance test now passes.")
        return True
    else:
        print("\n❌ The test failed unexpectedly.")
        return False

if __name__ == "__main__":
    if apply_changes():
        run_tests()
