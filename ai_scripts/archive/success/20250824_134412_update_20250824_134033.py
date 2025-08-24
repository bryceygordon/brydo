#!/usr/bin/env python3
"""
Fixes the TypeError in `tests/test_display_system.py`.

The `sample_tasks_for_filtering` fixture is updated to instantiate `Task`
objects correctly, using keyword arguments instead of `raw_line`. This will
allow the test to proceed to the assertion step.
"""
import os
import subprocess
import textwrap

# --- Configuration ---
FILE_TO_MODIFY = "tests/test_display_system.py"

# --- Script Logic ---
def apply_changes():
    """Applies the defined changes to the file."""
    print(f"--- Processing {FILE_TO_MODIFY} ---")
    
    try:
        with open(FILE_TO_MODIFY, 'r') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {FILE_TO_MODIFY} not found. Skipping.")
        return

    original_content = content

    # Define the old and new blocks
    old_fixture_block = textwrap.dedent("""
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
    """)

    new_fixture_block = textwrap.dedent("""
        @pytest.fixture
        def sample_tasks_for_filtering(self):
            \"\"\"Provides a list of tasks with various tags.\"\"\"
            return [
                Task(description="Task with parent tag @computer", tags=['computer']),
                Task(description="Task with child tag @email", tags=['email']),
                Task(description="Another child tag task @scripting", tags=['scripting']),
                Task(description="Task with unrelated tag @work", tags=['work']),
                Task(description="Task with another parent @home", tags=['home']),
                Task(description="Child of home @yard", tags=['yard'])
            ]
    """)

    # Perform the replacement
    if old_fixture_block in content:
        content = content.replace(old_fixture_block, new_fixture_block)
        with open(FILE_TO_MODIFY, 'w') as f:
            f.write(content)
        print(f"Successfully updated fixture in {FILE_TO_MODIFY}")
    else:
        print(f"Warning: Fixture block not found in {FILE_TO_MODIFY}. No changes made.")

def run_tests():
    """Runs the pytest suite to confirm the failure mode has changed."""
    print("\n--- Running tests ---")
    result = subprocess.run(["pytest", "-xvs"], capture_output=True, text=True)
    
    print("--- Test Output ---")
    print(result.stdout)
    print(result.stderr)

    if "AssertionError: assert 3 == 0" in result.stdout.replace(" ", ""):
        print("\n✅ Success! The test now fails with an AssertionError, as expected.")
        return True
    elif result.returncode == 0:
        print("\n🤔 Warning: Tests passed unexpectedly. Please review.")
        return True
    else:
        print("\n❌ Warning: The test failed with an unexpected error.")
        return False

if __name__ == "__main__":
    apply_changes()
    run_tests()
