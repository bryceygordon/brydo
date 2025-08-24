#!/usr/bin/env python3
"""
Fixes the TypeError in `tests/test_display_system.py` by providing all
required arguments (`raw_line` and `description`) to the Task constructor.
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
        with open(FILE_TO_MODIFY, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: {FILE_TO_MODIFY} not found. Skipping.")
        return

    # This block represents the state of the fixture after the last script ran
    old_fixture_block = textwrap.dedent("""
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

    new_fixture_block = textwrap.dedent("""
        @pytest.fixture
        def sample_tasks_for_filtering(self):
            \"\"\"Provides a list of tasks with various tags.\"\"\"
            # The Task constructor requires both raw_line and description.
            # For this test, we can make them identical.
            return [
                Task(raw_line="Task with parent tag @computer", description="Task with parent tag @computer", tags=['computer']),
                Task(raw_line="Task with child tag @email", description="Task with child tag @email", tags=['email']),
                Task(raw_line="Another child tag task @scripting", description="Another child tag task @scripting", tags=['scripting']),
                Task(raw_line="Task with unrelated tag @work", description="Task with unrelated tag @work", tags=['work']),
                Task(raw_line="Task with another parent @home", description="Task with another parent @home", tags=['home']),
                Task(raw_line="Child of home @yard", description="Child of home @yard", tags=['yard'])
            ]
    """)

    # We also need to handle the original state of the file, in case the last script failed
    original_broken_fixture = textwrap.dedent("""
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

    # Replace whichever version is present
    if old_fixture_block in content:
        content = content.replace(old_fixture_block, new_fixture_block)
    elif original_broken_fixture in content:
        content = content.replace(original_broken_fixture, new_fixture_block)
    else:
        print(f"Warning: Fixture block not found in {FILE_TO_MODIFY}. No changes made.")
        return False
        
    with open(FILE_TO_MODIFY, 'w') as f:
        f.write(content)
    print(f"Successfully updated fixture in {FILE_TO_MODIFY}")
    return True

def run_tests():
    """Runs the pytest suite to confirm the failure mode has changed."""
    print("\n--- Running tests ---")
    result = subprocess.run(["pytest", "-xvs", "tests/test_display_system.py"], capture_output=True, text=True)
    
    print("--- Test Output ---")
    print(result.stdout)
    print(result.stderr)

    if "AssertionError: assert 3 == 0" in result.stdout.replace(" ", ""):
        print("\n✅ Success! The test now fails with an AssertionError, as expected.")
        return True
    else:
        print("\n❌ The test failed with an unexpected error or passed incorrectly.")
        return False

if __name__ == "__main__":
    if apply_changes():
        run_tests()
