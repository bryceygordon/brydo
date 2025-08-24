#!/usr/bin/env python3
"""
Adds a new failing test for the color configuration system to
`tests/test_display_system.py`.
"""
import os
import subprocess
import textwrap

# --- Configuration ---
FILE_TO_MODIFY = "tests/test_display_system.py"

TEST_TO_APPEND = textwrap.dedent("""

class TestColorConfiguration:
    \"\"\"Tests the colorization of tasks based on configuration.\"""

    def test_task_with_configured_tag_is_colorized(self):
        \"\"\"
        A task with a tag defined in the color config should be wrapped in
        the correct ANSI color codes.
        \"\"\"
        # Arrange
        from otm.display import ColorizedDisplay
        from otm.task import Task

        # ANSI code for red text
        RED = "\\033[31m"
        RESET = "\\033[0m"

        task = Task(raw_line="A task with @work tag", description="A task with @work tag", tags=['work'])
        color_config = {
            'tags': {
                'work': 'red'
            }
        }
        
        display = ColorizedDisplay(color_config)

        # Act
        colorized_line = display.colorize_task(task)

        # Assert
        assert colorized_line.startswith(RED)
        assert colorized_line.endswith(RESET)
        assert "A task with @work tag" in colorized_line
""")

# --- Script Logic ---
def apply_changes():
    """Appends the new test to the test file."""
    print(f"--- Appending test to {FILE_TO_MODIFY} ---")
    try:
        with open(FILE_TO_MODIFY, 'a', encoding='utf-8') as f:
            f.write(TEST_TO_APPEND)
            
        print(f"Successfully appended new test to {FILE_TO_MODIFY}")
        return True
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

    if result.returncode != 0 and ("ModuleNotFoundError: No module named 'otm.display'" in result.stderr or "ImportError" in result.stderr):
        print("\n✅ Success! The new test failed with an ImportError as expected.")
        return True
    else:
        print("\n❌ The test did not fail as expected. It may have passed or failed with a different error.")
        return False

if __name__ == "__main__":
    if apply_changes():
        run_tests()
