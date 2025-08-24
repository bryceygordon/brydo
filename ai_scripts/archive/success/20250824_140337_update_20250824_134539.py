#!/usr/bin/env python3
"""
Updates the `Composer` class in `src/otm/composer.py` to accept a
configuration dictionary, resolving the TypeError in the test suite.
"""
import os
import subprocess
import textwrap

# --- Configuration ---
FILE_TO_MODIFY = "src/otm/composer.py"

FILE_CONTENT = textwrap.dedent("""
    from typing import Dict, List, Optional
    from otm.task import Task

    class Composer:
        \"\"\"Composes Task objects back into their string representation.\"\"\"

        def __init__(self, config: Optional[Dict] = None):
            self.config = config or {}

        def compose_line(self, task: Task) -> str:
            \"\"\"
            Composes a single task into its string representation.
            Placeholder implementation.
            \"\"\"
            # This is not a full implementation, it's just enough to
            # get past the TypeError and on to the AssertionError.
            parts = []
            if task.is_completed:
                parts.append("x")
            if task.number:
                parts.append(str(task.number))
            
            parts.append(task.description)
            
            return " ".join(parts)

        def compose_lines(self, tasks: List[Task]) -> List[str]:
            \"\"\"Composes a list of tasks into a list of strings.\"\"\"
            return [self.compose_line(task) for task in tasks]
""")

# --- Script Logic ---
def apply_changes():
    """Overwrites the file with the new class definition."""
    print(f"--- Overwriting {FILE_TO_MODIFY} ---")
    try:
        # ai_sync doesn't create this file, so we do it here.
        if not os.path.exists(FILE_TO_MODIFY):
             with open(FILE_TO_MODIFY, 'w') as f:
                f.write("# placeholder")

        with open(FILE_TO_MODIFY, 'w', encoding='utf-8') as f:
            f.write(FILE_CONTENT.strip() + os.linesep)
        print(f"Successfully overwrote {FILE_TO_MODIFY}")
        return True
    except Exception as e:
        print(f"Error overwriting file: {e}")
        return False

def run_tests():
    """Runs the pytest suite to confirm the failure mode has changed."""
    print("\n--- Running tests ---")
    result = subprocess.run(["pytest", "-xvs", "tests/test_display_system.py"], capture_output=True, text=True)
    
    print("--- Test Output ---")
    print(result.stdout)
    print(result.stderr)

    if "2 failed, 5 passed" in result.stdout and "AssertionError" in result.stdout:
        print("\n✅ Success! The new tests now fail with an AssertionError as expected.")
        return True
    else:
        print("\n❌ The test did not fail as expected. Please review.")
        return False

if __name__ == "__main__":
    if apply_changes():
        run_tests()
