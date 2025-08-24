#!/usr/bin/env python3
"""
Fixes the indentation bug in `Composer.compose_line` by removing an
incorrect `.strip()` call and refining the string construction.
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
            # 1. Handle indentation separately
            indentation = "    " * task.indentation_level if task.indentation_level > 0 else ""

            # 2. Collect all other parts
            main_parts = []
            if task.is_completed:
                main_parts.append("x")
            if task.number:
                main_parts.append(str(task.number))
            
            main_parts.append(task.description)

            if task.tags:
                main_parts.extend([f"@{tag}" for tag in task.tags])
            
            if task.priority > 0:
                main_parts.append(f"p:{task.priority}")
            if task.creation_date:
                main_parts.append(f"c:{task.creation_date.strftime('%Y-%m-%d')}")
            if task.start_date:
                main_parts.append(f"s:{task.start_date.strftime('%Y-%m-%d')}")
            if task.due_date:
                main_parts.append(f"d:{task.due_date.strftime('%Y-%m-%d')}")

            # Conditionally append virtual tags
            if self.config.get('expose_virtual_tags', False):
                if task.virtual_tags:
                    main_parts.extend(task.virtual_tags)
            
            # 3. Join main parts with spaces and combine with indentation
            return indentation + " ".join(main_parts)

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
        print("\n- A test failure may have occurred, or there is another issue.")
        return False

if __name__ == "__main__":
    if apply_changes():
        run_tests()
