#!/usr/bin/env python3
"""
Corrects the test fixture in `tests/test_display_system.py` using a
robust, non-destructive regular expression. This resolves all syntax
and type errors in the test file.
"""
import os
import subprocess
import textwrap
import re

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
        return False

    # The full, correct implementation of the fixture.
    new_fixture_text = textwrap.dedent("""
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

    # This robust regex finds the start of the fixture and matches everything
    # up to the beginning of the next function definition, preventing over-matching.
    pattern = re.compile(
        r"(@pytest\.fixture\n\s+def sample_tasks_for_filtering\(self\):.*?)(?=\n\s+def test_filtering_by_parent_tag_includes_children)", 
        re.DOTALL
    )

    if pattern.search(content):
        # Indent the new fixture to match the class indentation (4 spaces)
        indented_new_fixture = textwrap.indent(new_fixture_text, '    ')
        # Add a newline to properly separate it from the next function
        new_content = pattern.sub(indented_new_fixture + "\\n", content, count=1)
        
        with open(FILE_TO_MODIFY, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Successfully fixed the fixture in {FILE_TO_MODIFY}")
        return True
    else:
        print(f"Error: Could not find the `sample_tasks_for_filtering` fixture to replace.")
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
    from otm.task import Task
    import pytest
    
    if apply_changes():
        run_tests()
