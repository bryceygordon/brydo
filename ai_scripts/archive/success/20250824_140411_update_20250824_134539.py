#!/usr/bin/env python3
"""
Implements the virtual tag exposure logic in `src/otm/composer.py`.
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
            Composes a single task into its string representation, conditionally
            including virtual tags based on configuration.
            \"\"\"
            parts = []
            if task.is_completed:
                parts.append("x")
            if task.number:
                parts.append(str(task.number))
            
            parts.append(task.description)

            if task.tags:
                for tag in task.tags:
                    parts.append(f"@{tag}")

            # Conditionally append virtual tags
            if self.config.get('expose_virtual_tags', False):
                if task.virtual_tags:
                    parts.extend(task.virtual_tags)
            
            return " ".join(parts)

        def compose_lines(self, tasks: List[Task]) -> List[str]:
            \"\"\"Composes a list of tasks into a list of strings.\"\"\"
            # This method needs to be aware of the config as well, so it
            # should pass it to a new Composer instance if one is not provided.
            # For now, we assume the Composer is instantiated correctly.
            return [self.compose_line(task) for task in tasks]
""")

# --- Script Logic ---
def apply_changes():
    """Overwrites the file with the new class definition."""
    print(f"--- Overwriting {FILE_TO_MODIFY} ---")
    try:
        with open(FILE_TO_MODIFY, 'w', encoding='utf-8') as f:
            f.write(FILE_CONTENT.strip() + os.linesep)
        print(f"Successfully overwrote {FILE_TO_MODIFY}")
        return True
    except Exception as e:
        print(f"Error overwriting file: {e}")
        return False

def run_tests():
    """Runs the pytest suite to confirm the tests now pass."""
    print("\n--- Running tests ---")
    result = subprocess.run(["pytest", "-xvs", "tests/test_display_system.py"], capture_output=True, text=True)
    
    print("--- Test Output ---")
    print(result.stdout)
    print(result.stderr)

    if "7 passed" in result.stdout and result.returncode == 0:
        print("\n✅ Success! All 7 tests in `test_display_system.py` now pass.")
        return True
    else:
        print("\n❌ A test failed unexpectedly.")
        return False

if __name__ == "__main__":
    if apply_changes():
        run_tests()
