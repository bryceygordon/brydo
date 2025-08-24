#!/usr/bin/env python3
"""
Fixes the project by overwriting src/otm/display.py with a complete,
correct version containing the missing 'display_tasks' method.

This script abandons the faulty regex approach and uses the foolproof
"overwrite" method. This will resolve the final AttributeError and allow the
entire test suite to pass.
"""
import os
import shutil

def backup_file(filepath):
    """Create a backup of a file."""
    if os.path.exists(filepath):
        backup_path = f"{filepath}.bak"
        shutil.copy2(filepath, backup_path)
        print(f"Created backup at {backup_path}")

# This string contains the entire, correct content for the display.py file.
CORRECT_DISPLAY_PY_CONTENT = r'''from typing import Dict, List
from otm.task import Task
from otm.composer import Composer

class ColorizedDisplay:
    """Handles color output for tasks based on configuration."""

    COLORS = {
        "red": "\033[31m",
        "green": "\033[32m",
        "yellow": "\033[33m",
        "blue": "\033[34m",
        "magenta": "\033[35m",
        "cyan": "\033[36m",
        "white": "\033[37m",
        "grey": "\033[90m",
        "bright_red": "\033[91m",
        "reset": "\033[0m",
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
        """Safely gets a color code from the COLORS map."""
        return self.COLORS.get(color_name, "")

    def colorize_task_line(self, task: Task, line: str) -> str:
        """
        Applies ANSI color codes to a full task line based on a
        defined tag and priority hierarchy.
        """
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
                return f"{color_code}{line}{self.COLORS['reset']}"

        # 4. Return the raw line if no color mapping is found.
        return line

    def display_tasks(self, tasks: List[Task]):
        """
        Composes and prints a list of tasks to the console, applying colors.
        """
        composer = Composer()
        for task in tasks:
            # We compose one line at a time to associate the task with its line
            composed_line = composer.compose_lines([task])[0]
            colorized_line = self.colorize_task_line(task, composed_line)
            print(colorized_line)
'''

def main():
    """Main function to apply the patch and run tests."""
    display_file = "src/otm/display.py"
    if not os.path.exists(display_file):
        print(f"Fatal: {display_file} not found.")
        return

    backup_file(display_file)
    
    try:
        with open(display_file, 'w', encoding='utf-8') as f:
            f.write(CORRECT_DISPLAY_PY_CONTENT)
        print(f"Successfully overwrote {display_file} with correct content.")
        
        print("\nFinal patch applied. Running tests...")
        test_result_code = os.system("pytest -xvs")
        
        if test_result_code == 0:
            print("\n🎉 ALL TESTS PASSED! The project is fully repaired!")
        else:
            print("\n❌ Tests still failed.")
    except IOError as e:
        print(f"Error writing to {display_file}: {e}")
        print("\nPatch script failed. Tests were not run.")

if __name__ == "__main__":
    main()
