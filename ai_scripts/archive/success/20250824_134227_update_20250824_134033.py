#!/usr/bin/env python3
"""
Creates the initial test suite for Feature 7.4: Advanced Display System.

This script adds the new file `tests/test_display_system.py` and includes
the first failing test for the tag inheritance feature.
"""
import os
import subprocess
import textwrap

# --- Configuration ---
NEW_FILE_PATH = "tests/test_display_system.py"

NEW_FILE_CONTENT = textwrap.dedent("""
    \"\"\"
    Tests for Feature 7.4: Advanced Display System
    - Tag Inheritance
    - Color Configuration
    - Virtual Tag Exposure
    \"\"\"
    import pytest
    from otm.task import Task
    from otm.filter import TagFilter # This will fail to import initially

    class TestTagInheritance:
        \"\"\"Tests the tag inheritance system for filtering.\"\"\"

        @pytest.fixture
        def tag_inheritance_config(self):
            \"\"\"Provides a sample tag inheritance configuration.\"\"\"
            return {
                'computer': ['internet', 'email', 'scripting'],
                'home': ['yard', 'kitchen', 'house']
            }

        @pytest.fixture
        def sample_tasks_for_filtering(self):
            \"\"\"Provides a list of tasks with various tags.\"\"\"
            tasks = [
                Task(raw_line="Task with parent tag @computer"),
                Task(raw_line="Task with child tag @email"),
                Task(raw_line="Another child tag task @scripting"),
                Task(raw_line="Task with unrelated tag @work"),
                Task(raw_line="Task with another parent @home"),
                Task(raw_line="Child of home @yard")
            ]
            # Manually set tags for simplicity in testing
            tasks[0].tags = ['computer']
            tasks[1].tags = ['email']
            tasks[2].tags = ['scripting']
            tasks[3].tags = ['work']
            tasks[4].tags = ['home']
            tasks[5].tags = ['yard']
            return tasks

        def test_filtering_by_parent_tag_includes_children(self, tag_inheritance_config, sample_tasks_for_filtering):
            \"\"\"
            Filtering by a parent tag (e.g., 'computer') should return tasks
            with that tag AND tasks with any of its child tags (e.g., 'email').
            \"\"\"
            # Arrange
            tag_filter = TagFilter(tag_inheritance_config)
            
            # Act
            filtered_tasks = tag_filter.filter(sample_tasks_for_filtering, 'computer')
            
            # Assert
            descriptions = {t.description for t in filtered_tasks}
            assert len(filtered_tasks) == 3
            assert "Task with parent tag @computer" in descriptions
            assert "Task with child tag @email" in descriptions
            assert "Another child tag task @scripting" in descriptions
            assert "Task with unrelated tag @work" not in descriptions

""")

# --- Script Logic ---
def create_file():
    """Creates the new test file with the specified content."""
    if os.path.exists(NEW_FILE_PATH):
        print(f"Warning: File {NEW_FILE_PATH} already exists. Overwriting.")
    
    print(f"--- Creating {NEW_FILE_PATH} ---")
    try:
        with open(NEW_FILE_PATH, 'w', encoding='utf-8') as f:
            f.write(NEW_FILE_CONTENT.strip() + os.linesep)
        print(f"Successfully created {NEW_FILE_PATH}")
        return True
    except Exception as e:
        print(f"Error creating file: {e}")
        return False

def run_tests():
    """Runs the pytest suite to confirm the new test fails as expected."""
    print("\n--- Running tests ---")
    # We expect this to fail with an ImportError, so we don't check the return code
    result = subprocess.run(["pytest", "-xvs"], capture_output=True, text=True)
    
    print("--- Test Output (should show an error) ---")
    print(result.stdout)
    print(result.stderr)
    
    if "ImportError: cannot import name 'TagFilter' from 'otm.filter'" in result.stderr or "ModuleNotFoundError: No module named 'otm.filter'" in result.stderr:
        print("\n✅ Success! The test failed as expected with an ImportError.")
        return True
    else:
        print("\n❌ Warning: The test did not fail with the expected ImportError.")
        return False

if __name__ == "__main__":
    if create_file():
        run_tests()
