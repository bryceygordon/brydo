#!/usr/bin/env python3
"""
Fully implements the `compose_line` method in `src/otm/composer.py`
to correctly format all task attributes into a string.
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
            Composes a single task into its full string representation.
            \"\"\"
            parts = []

            # 1. Indentation
            if task.indentation_level > 0:
                parts.append("    " * task.indentation_level)

            # 2. Completion and Number
            if task.is_completed:
                parts.append(f"x ")
            if task.number:
                parts.append(f"{task.number} ")

            # 3. Description and Tags
            description_and_tags = [task.description]
            if task.tags:
                description_and_tags.extend([f"@{tag}" for tag in task.tags])
            parts.append(" ".join(description_and_tags))

            # 4. Priority and Dates
            if task.priority > 0:
                parts.append(f" p:{task.priority}")
            if task.creation_date:
                parts.append(f" c:{task.creation_date.strftime('%Y-%m-%d')}")
            if task.start_date:
                parts.append(f" s:{task.start_date.strftime('%Y-%m-%d')}")
            if task.due_date:
                parts.append(f" d:{task.due_date.strftime('%Y-%m-%d')}")

            # 5. Conditionally append virtual tags
            if self.config.get('expose_virtual_tags', False):
                if task.virtual_tags:
                    parts.append(" ")
                    parts.extend(task.virtual_tags)
            
            return "".join(parts).strip()

        def compose_lines(self, tasks: List[Task]) -> List[str]:
            \"\"\"Composes a list of tasks into a list of strings.\"\"\"
            return [self.compose_line(task) for task in tasks]
""")

# --- Script Logic ---
def apply_changes():
    """Overwrites the composer.py file with the new class definition."""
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
    """Runs the full pytest suite."""
    print("\n--- Running tests ---")
    result = subprocess.run(["pytest", "-xvs"], capture_output=True, text=True)
    
    print("--- Test Output ---")
    print(result.stdout)
    print(result.stderr)

    if result.returncode == 0:
        print("\n✅ Success! All tests are now passing.")
        return True
    else:
        print("\n- An expected test failure may have occurred, or there is another issue.")
        return False

if __name__ == "__main__":
    if apply_changes():
        run_tests()
