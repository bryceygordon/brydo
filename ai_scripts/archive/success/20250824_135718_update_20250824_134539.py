#!/usr/bin/env python3
"""
Adds a new failing test for the color hierarchy feature to
`tests/test_display_system.py`.
"""
import os
import subprocess
import textwrap

# --- Configuration ---
FILE_TO_MODIFY = "tests/test_display_system.py"

TEST_TO_APPEND = textwrap.dedent("""

    def test_color_hierarchy_applies_highest_priority_color(self):
        \"\"\"
        If a task has multiple tags with colors, the one from the highest-priority
        virtual tag should be used for the whole line.
        \"\"\"
        # Arrange
        from otm.display import ColorizedDisplay
        from otm.task import Task

        YELLOW = "\\033[33m"
        RESET = "\\033[0m"

        # This task has a regular tag 'work' (red) and a virtual tag '@@due' (yellow).
        # '@@due' has higher priority, so the whole line should be yellow.
        task = Task(
            raw_line="Due task @work",
            description="Due task @work",
            tags=['work'],
            virtual_tags=['@@due']
        )
        color_config = {
            'tags': { 'work': 'red' },
            'virtual_tags': { '@@due': 'yellow' }
        }
        
        display = ColorizedDisplay(color_config)

        # Act
        colorized_line = display.colorize_task(task)

        # Assert
        assert colorized_line.startswith(YELLOW)
        assert colorized_line.endswith(RESET)
        assert "Due task @work" in colorized_line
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

    if "1 failed, 3 passed" in result.stdout:
        print("\n✅ Success! The new test failed with an AssertionError as expected.")
        return True
    else:
        print("\n❌ The test did not fail as expected.")
        return False

if __name__ == "__main__":
    if apply_changes():
        run_tests()
