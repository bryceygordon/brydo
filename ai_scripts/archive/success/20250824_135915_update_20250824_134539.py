#!/usr/bin/env python3
"""
Adds a new failing test for priority-based colorization to
`tests/test_display_system.py`.
"""
import os
import subprocess
import textwrap

# --- Configuration ---
FILE_TO_MODIFY = "tests/test_display_system.py"

TEST_TO_APPEND = textwrap.dedent("""

        def test_priority_color_overrides_regular_tag_color(self):
            \"\"\"
            A color defined for a priority level should override a regular tag color.
            \"\"\"
            # Arrange
            from otm.display import ColorizedDisplay
            from otm.task import Task

            BRIGHT_RED = "\\033[91m"
            RESET = "\\033[0m"

            # This task has a 'work' tag (red) but a high priority (bright_red).
            # The priority color should take precedence.
            task = Task(
                raw_line="Urgent task @work p:4",
                description="Urgent task @work p:4",
                tags=['work'],
                priority=4
            )
            color_config = {
                'tags': { 'work': 'red' },
                'priorities': {
                    'high': 'bright_red',
                    'medium': 'yellow',
                    'low': 'white'
                }
            }
            
            display = ColorizedDisplay(color_config)

            # Act
            colorized_line = display.colorize_task(task)

            # Assert
            assert colorized_line.startswith(BRIGHT_RED)
            assert colorized_line.endswith(RESET)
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

    if "1 failed, 4 passed" in result.stdout:
        print("\n✅ Success! The new test failed with an AssertionError as expected.")
        return True
    else:
        print("\n❌ The test did not fail as expected.")
        return False

if __name__ == "__main__":
    if apply_changes():
        run_tests()
