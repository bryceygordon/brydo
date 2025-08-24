#!/usr/bin/env python3
"""
Adds a new failing test for the virtual tag exposure feature to
`tests/test_display_system.py`.
"""
import os
import subprocess
import textwrap

# --- Configuration ---
FILE_TO_MODIFY = "tests/test_display_system.py"

TEST_TO_APPEND = textwrap.dedent("""

class TestVirtualTagExposure:
    \"\"\"Tests the conditional display of virtual tags.\"\"\"

    def test_virtual_tags_are_exposed_when_configured(self):
        \"\"\"
        If `expose_virtual_tags` is true, virtual tags should be appended
        to the composed task line.
        \"\"\"
        # Arrange
        from otm.composer import Composer
        from otm.task import Task

        task = Task(
            raw_line="A task with a virtual tag",
            description="A task with a virtual tag",
            virtual_tags=['@@due', '@@child']
        )
        # In a real scenario, this would come from the Config object.
        # We pass it directly to the composer for this test.
        config = {'expose_virtual_tags': True}
        composer = Composer(config)

        # Act
        composed_line = composer.compose_line(task)

        # Assert
        assert "@@due" in composed_line
        assert "@@child" in composed_line

    def test_virtual_tags_are_hidden_when_configured(self):
        \"\"\"
        If `expose_virtual_tags` is false, virtual tags should not be
        appended to the composed task line.
        \"\"\"
        # Arrange
        from otm.composer import Composer
        from otm.task import Task

        task = Task(
            raw_line="A task with a virtual tag",
            description="A task with a virtual tag",
            virtual_tags=['@@due', '@@child']
        )
        config = {'expose_virtual_tags': False}
        composer = Composer(config)

        # Act
        composed_line = composer.compose_line(task)

        # Assert
        assert "@@due" not in composed_line
        assert "@@child" not in composed_line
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
    """Runs the pytest suite to confirm the new tests fail as expected."""
    print("\n--- Running tests ---")
    result = subprocess.run(["pytest", "-xvs", FILE_TO_MODIFY], capture_output=True, text=True)
    
    print("--- Test Output ---")
    print(result.stdout)
    print(result.stderr)

    if "2 failed, 5 passed" in result.stdout:
        print("\n✅ Success! The new tests failed as expected.")
        return True
    else:
        print("\n❌ The tests did not fail as expected.")
        return False

if __name__ == "__main__":
    if apply_changes():
        run_tests()
