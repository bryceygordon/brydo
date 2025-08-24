#!/usr/bin/env python3
"""
Implements the `ColorizedDisplay` class in `src/otm/display.py`
to make the colorization test pass.
"""
import os
import subprocess
import textwrap

# --- Configuration ---
FILE_TO_MODIFY = "src/otm/display.py"

FILE_CONTENT = textwrap.dedent("""
    from typing import Dict
    from otm.task import Task

    class ColorizedDisplay:
        \"\"\"Handles color output for tasks based on configuration.\"\"\"

        COLORS = {
            "red": "\\033[31m",
            "green": "\\033[32m",
            "yellow": "\\033[33m",
            "blue": "\\033[34m",
            "magenta": "\\033[35m",
            "cyan": "\\033[36m",
            "white": "\\033[37m",
            "grey": "\\033[90m",
            "bright_red": "\\033[91m",
            "reset": "\\033[0m",
        }

        def __init__(self, color_config: Dict):
            self.config = color_config.get('tags', {})

        def colorize_task(self, task: Task) -> str:
            \"\"\"
            Applies ANSI color codes to a task's description based on its tags.
            \"\"\"
            for tag in task.tags:
                if tag in self.config:
                    color_name = self.config[tag]
                    color_code = self.COLORS.get(color_name)
                    if color_code:
                        return f"{color_code}{task.description}{self.COLORS['reset']}"
            
            # Return the raw description if no color mapping is found
            return task.description
""")

# --- Script Logic ---
def apply_changes():
    """Overwrites the file with the implemented class."""
    print(f"--- Overwriting {FILE_TO_MODIFY} ---")
    try:
        with open(FILE_TO_MODIFY, 'w', encoding='utf-8') as f:
            f.write(FILE_CONTENT.strip() + os.linesep)
        print(f"Successfully overwrote {FILE_TO_MODIFY}")
        return True
    except Exception as e:
        print(f"Error creating file: {e}")
        return False

def run_tests():
    """Runs the pytest suite to confirm the test now passes."""
    print("\n--- Running tests ---")
    result = subprocess.run(["pytest", "-xvs", "tests/test_display_system.py"], capture_output=True, text=True)
    
    print("--- Test Output ---")
    print(result.stdout)
    print(result.stderr)

    if "3 passed" in result.stdout and result.returncode == 0:
        print("\n✅ Success! All tests in `test_display_system.py` now pass.")
        return True
    else:
        print("\n❌ A test failed unexpectedly.")
        return False

if __name__ == "__main__":
    if apply_changes():
        run_tests()
