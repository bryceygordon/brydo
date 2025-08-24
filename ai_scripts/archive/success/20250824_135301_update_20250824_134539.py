#!/usr/bin/env python3
"""
Adds a new failing test to `tests/test_display_system.py` to handle
the `@private` tag exclusion rule for tag inheritance.
"""
import os
import subprocess
import textwrap

# --- Configuration ---
FILE_TO_MODIFY = "tests/test_display_system.py"

TEST_TO_APPEND = textwrap.dedent("""

    def test_private_tagged_children_are_excluded(self, tag_inheritance_config):
        \"\"\"
        A child task marked with @private should be excluded from the parent filter.
        \"\"\"
        # Arrange
        tasks = [
            Task(raw_line="Public email task", description="Public email task", tags=['email', 'work']),
            Task(raw_line="Private email task", description="Private email task", tags=['email', 'private'])
        ]
        tag_filter = TagFilter(tag_inheritance_config)
        
        # Act
        filtered_tasks = tag_filter.filter(tasks, 'computer')
        
        # Assert
        assert len(filtered_tasks) == 1
        assert filtered_tasks[0].description == "Public email task"
""")

# --- Script Logic ---
def apply_changes():
    """Appends the new test to the test file."""
    print(f"--- Appending test to {FILE_TO_MODIFY} ---")
    try:
        with open(FILE_TO_MODIFY, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Find the end of the TestTagInheritance class to append the new method
        class_end_marker = "assert \"Task with unrelated tag @work\" not in descriptions"
        if class_end_marker not in content:
            print(f"Error: Could not find the anchor point in the test file.")
            return False

        # Indent the new test to match the class method indentation (8 spaces)
        indented_test = textwrap.indent(TEST_TO_APPEND, ' ' * 4)

        with open(FILE_TO_MODIFY, 'a', encoding='utf-8') as f:
            f.write(indented_test)
            
        print(f"Successfully appended new test to {FILE_TO_MODIFY}")
        return True

    except FileNotFoundError:
        print(f"Error: {FILE_TO_MODIFY} not found.")
        return False
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return False

def run_tests():
    """Runs the pytest suite to confirm the new test fails as expected."""
    print("\n--- Running tests ---")
    result = subprocess.run(["pytest", "-xvs", FILE_TO_MODIFY], capture_output=True, text=True)
    
    print("--- Test Output ---")
    print(result.stdout)
    print(result.stderr)

    if "1 failed, 1 passed" in result.stdout:
        print("\n✅ Success! The new test failed with an AssertionError as expected.")
        return True
    else:
        print("\n❌ The test did not fail as expected.")
        return False

if __name__ == "__main__":
    # Add necessary imports for the script to be self-validating
    from otm.task import Task
    from otm.filter import TagFilter
    import pytest

    if apply_changes():
        run_tests()
