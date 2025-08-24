#!/usr/bin/env python3
"""
Implements priority-based colorization in `src/otm/display.py`.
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

        # This hierarchy is checked in order. The first match wins.
        COLOR_HIERARCHY = [
            '@@no', '@@notyet', '@@blocked', '@@waiting',
            '@@overdue', '@@due', '@@upcoming'
        ]

        def __init__(self, color_config: Dict):
            self.tag_colors = color_config.get('tags', {})
            self.virtual_tag_colors = color_config.get('virtual_tags', {})
            self.priority_colors = color_config.get('priorities', {})

        def _get_color_code(self, color_name: str) -> str:
            \"\"\"Safely gets a color code from the COLORS map.\"\"\"
            return self.COLORS.get(color_name)

        def colorize_task(self, task: Task) -> str:
            \"\"\"
            Applies ANSI color codes to a task's description based on a
            defined tag and priority hierarchy.
            \"\"\"
            color_to_apply = None

            # 1. Check for high-priority virtual tags first.
            if task.virtual_tags:
                for vtag in self.COLOR_HIERARCHY:
                    if vtag in task.virtual_tags and vtag in self.virtual_tag_colors:
                        color_to_apply = self.virtual_tag_colors[vtag]
                        break
            
            # 2. If no virtual tag color, check for priority.
            if not color_to_apply and task.priority > 0:
                if task.priority >= 4 and 'high' in self.priority_colors:
                    color_to_apply = self.priority_colors['high']
                elif task.priority >= 2 and 'medium' in self.priority_colors:
                    color_to_apply = self.priority_colors['medium']
                elif 'low' in self.priority_colors:
                    color_to_apply = self.priority_colors['low']

            # 3. If still no color, check regular tags.
            if not color_to_apply and task.tags:
                for tag in task.tags:
                    if tag in self.tag_colors:
                        color_to_apply = self.tag_colors[tag]
                        break
            
            # Apply the determined color, if any.
            if color_to_apply:
                color_code = self._get_color_code(color_to_apply)
                if color_code:
                    return f"{color_code}{task.description}{self.COLORS['reset']}"
            
            # 4. Return the raw description if no color mapping is found.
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
    """Runs the pytest suite to confirm all tests now pass."""
    print("\n--- Running tests ---")
    result = subprocess.run(["pytest", "-xvs", "tests/test_display_system.py"], capture_output=True, text=True)
    
    print("--- Test Output ---")
    print(result.stdout)
    print(result.stderr)

    if "5 passed" in result.stdout and result.returncode == 0:
        print("\n✅ Success! All 5 tests in `test_display_system.py` now pass.")
        return True
    else:
        print("\n❌ A test failed unexpectedly.")
        return False

if __name__ == "__main__":
    if apply_changes():
        run_tests()
