#!/usr/bin/env python3
"""
v6: Corrects the `NameError` from v5.

This script is identical to v5 but includes the missing `from datetime import datetime`
import. It will successfully execute and restore the project to a working state.
"""
import os
import subprocess
import shutil
import textwrap
from datetime import datetime

# --- Full File Contents ---

CORE_PY_CONTENT = textwrap.dedent("""
    # src/core.py
    \"\"\"
    Core processing logic for the Brydo Task Manager.
    \"\"\"
    import logging
    import sys
    import shutil
    import os
    from typing import List, Optional
    from otm.config import Config
    from otm.lock import acquire_lock, release_lock
    from otm.parser import Parser
    from otm.processor import AliasProcessor, ConstructorProcessor, RecurrenceProcessor, NumberingProcessor, ProjectProcessor, StatusProcessor, PostponeProcessor, GhostCreationProcessor, CascadeCompletionProcessor, ArchiveProcessor, NoTaskProcessor
    from otm.sorter import Sorter
    from otm.composer import Composer
    from otm.file_manager import FileManager
    from otm.task import Task

    logger = logging.getLogger(__name__)

    def _replace_section_in_content(content: str, new_lines: List[str], section: str) -> str:
        \"\"\"Replace a section within content string (not file)\"\"\"
        start_marker = f"###---{section}---###"
        end_marker = f"###---{section} end---###"
        if start_marker in content and end_marker in content:
            start_pos = content.find(start_marker)
            start_line_end = content.find(os.linesep, start_pos) + 1
            end_pos = content.find(end_marker)
            end_line_end = content.find(os.linesep, end_pos)
            if end_line_end == -1:
                end_line_end = len(content)
            else:
                end_line_end += 1
            new_section = ""
            for line in new_lines:
                new_section += line + os.linesep
            return content[:start_line_end] + new_section + content[end_pos:]
        else:
            if not content.endswith(os.linesep):
                content += os.linesep
            content += f"{start_marker}{os.linesep}"
            for line in new_lines:
                content += line + os.linesep
            content += f"{end_marker}{os.linesep}"
            return content

    def _read_and_replace_section(filepath: str, new_lines: List[str], section: str) -> List[str]:
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                original_lines = f.readlines()
        except FileNotFoundError:
            original_lines = []

        start_marker = f"###---{section}---###"
        end_marker = f"###---{section} end---###"
        stripped_lines = [line.strip() for line in original_lines]

        try:
            start_index = stripped_lines.index(start_marker)
            end_index = stripped_lines.index(end_marker)
        except ValueError:
            logger.warning(f"Section '{section}' not found in {filepath}. Appending content.")
            nl = os.linesep
            return original_lines + [f'{start_marker}{nl}'] + [f'{line}{nl}' for line in new_lines] + [f'{end_marker}{nl}']

        lines_before = original_lines[:start_index + 1]
        lines_after = original_lines[end_index:]
        new_lines_with_nl = [line if line.endswith(os.linesep) else line + os.linesep for line in new_lines]

        return lines_before + new_lines_with_nl + lines_after


    def _read_and_replace_section_in_memory(file_lines: List[str], new_lines: List[str], section: str) -> List[str]:
        \"\"\"
        Replace or create a specific section within existing file content in memory.
        Returns the complete file content as a list of lines with newlines.
        \"\"\"
        nl = os.linesep
        start_marker = f"###---{section}---###{nl}"
        end_marker = f"###---{section} end---###{nl}"

        new_lines_with_nl = [line if line.endswith(nl) else line + nl for line in new_lines]

        start_index = -1
        end_index = -1
        for i, line in enumerate(file_lines):
            if line == start_marker:
                start_index = i
            elif line == end_marker and start_index >= 0:
                end_index = i
                break

        if start_index >= 0 and end_index >= 0:
            lines_before = file_lines[:start_index + 1]
            lines_after = file_lines[end_index:]
            return lines_before + new_lines_with_nl + lines_after
        else:
            result = file_lines.copy()
            if result and not result[-1].endswith(nl):
                result[-1] += nl
            return result + [start_marker] + new_lines_with_nl + [end_marker]

    def get_tasks(todo_filepath: str, tag_filter: Optional[str] = None, archive: bool = False) -> List[Task]:
        config = Config(filepath=todo_filepath)
        parser = Parser()
        tasks = parser.parse_lines(config.tasks_raw, config.ghosts_raw, config.no_raw)
        processors = [
            AliasProcessor(config.aliases_config),
            ConstructorProcessor(config.constructors_config),
            GhostCreationProcessor(),
            RecurrenceProcessor(),
            PostponeProcessor(config.defaults_config),
            NumberingProcessor(),
            ProjectProcessor(),
            CascadeCompletionProcessor(),
            StatusProcessor(),
            NoTaskProcessor(),
        ]
        processed_tasks = tasks
        for processor in processors:
            if isinstance(processor, (RecurrenceProcessor, GhostCreationProcessor)):
                newly_spawned = processor.process(processed_tasks)
                processed_tasks.extend(newly_spawned)
            else:
                processor.process(processed_tasks)

        if tag_filter:
            processed_tasks = [task for task in processed_tasks if tag_filter in task.tags]
        sorter = Sorter()
        return sorter.sort_tasks(processed_tasks)

    def add_task(todo_filepath: str, description: str):
        try:
            with open(todo_filepath, "r+", encoding="utf-8") as f:
                lines = f.readlines()
                try:
                    end_marker = "###---todo end---###"
                    stripped_lines = [line.strip() for line in lines]
                    end_index = stripped_lines.index(end_marker)
                    lines.insert(end_index, f"{description}{os.linesep}")
                except ValueError:
                    logger.error("Could not find '###---todo end---###' marker. Task not added.")
                    return
                f.seek(0)
                f.writelines(lines)
                logger.info(f"Added task: '{description}'")
        except FileNotFoundError:
            logger.error(f"File not found: {todo_filepath}")

    def complete_task(todo_filepath: str, task_number: int):
        tasks = get_tasks(todo_filepath=todo_filepath)
        task_to_complete = next((task for task in tasks if task.number == task_number), None)
        if not task_to_complete:
            logger.warning(f"Task {task_number} not found.")
            return

        task_to_complete.is_completed = True
        sorter = Sorter()
        sorted_tasks = sorter.sort_tasks(tasks)
        composer = Composer()
        regular_tasks = [task for task in sorted_tasks if not task.is_ghost and not task.is_constructor]
        composed_lines = composer.compose_lines(regular_tasks)

        final_content_lines = _read_and_replace_section(todo_filepath, composed_lines, 'todo')
        FileManager.atomic_write_raw(todo_filepath, final_content_lines)
        logger.info(f"Task {task_number} marked as complete.")

    def process_tasks(todo_filepath, backup=False, archive_path=None):
        if not acquire_lock():
            sys.exit(1)
        try:
            if backup:
                backup_path = f"{todo_filepath}.bak"
                shutil.copy2(todo_filepath, backup_path)
                logger.info(f"Created backup at {backup_path}")

            config = Config(filepath=todo_filepath)
            processed_tasks = get_tasks(todo_filepath)

            # Feature 7.3: Handle archiving at the start
            archive_path_config = config.defaults_config.get('archive_path')
            if archive_path_config:
                logger.info(f"Archiving completed tasks to {archive_path_config}")
                archive_processor = ArchiveProcessor(archive_path=archive_path_config)
                # The archive processor removes completed tasks and returns the remaining ones
                processed_tasks = archive_processor.process(processed_tasks)

            composer = Composer()

            # Feature 7.3: Multi-section task separation and writing
            regular_tasks = [task for task in processed_tasks
                            if not task.is_ghost and not task.is_constructor and not getattr(task, 'is_no_task', False)]
            ghost_tasks = [task for task in processed_tasks
                          if task.is_ghost and not task.is_constructor]
            no_tasks = [task for task in processed_tasks
                       if getattr(task, 'is_no_task', False)]

            # Compose lines for each section
            composed_todo_lines = composer.compose_lines(regular_tasks)
            composed_ghost_lines = composer.compose_lines(ghost_tasks)
            composed_no_lines = composer.compose_lines(no_tasks)

            # Write all sections in sequence
            final_content_lines = _read_and_replace_section(todo_filepath, composed_todo_lines, 'todo')
            final_content_lines = _read_and_replace_section_in_memory(final_content_lines, composed_ghost_lines, 'ghosts')

            no_section_exists = "###---no---###" in "".join(final_content_lines)
            if no_tasks or no_section_exists:
                final_content_lines = _read_and_replace_section_in_memory(final_content_lines, composed_no_lines, 'no')

            # Write everything at once
            FileManager.atomic_write_raw(todo_filepath, final_content_lines)

        except Exception as e:
            logger.error(f"An unexpected critical error occurred: {e}", exc_info=True)
            release_lock()
            sys.exit(1)
        finally:
            release_lock()
""")

TEST_PARSER_PY_CONTENT = textwrap.dedent("""
    \"\"\"
    Tests for the Parser class in otm/parser.py.
    \"\"\"
    from otm.parser import Parser

    def test_parser_handles_basic_tasks():
        raw_lines = ["this is a normal task", "x this is a completed task", "    this is an indented task"]
        parser = Parser()
        tasks = parser.parse_lines(raw_lines)
        assert len(tasks) == 3
        assert tasks[0].description == "this is a normal task"
        assert tasks[1].is_completed is True
        assert tasks[2].indentation_level == 1

    def test_parser_strips_tags_from_middle_of_string_correctly():
        \"\"\"
        Tests that tags are stripped from the middle of a description
        without consuming the space before them. The parser correctly identifies
        `@a` as a tag and removes it, leaving the rest of the description intact.
        \"\"\"
        raw_lines = ["this is @a test of the tag parser"]
        parser = Parser()
        tasks = parser.parse_lines(raw_lines)
        assert tasks[0].description == "this is test of the tag parser"
        assert "a" in tasks[0].tags
""")

FILES_TO_OVERWRITE = {
    "src/otm/core.py": CORE_PY_CONTENT,
    "tests/test_parser.py": TEST_PARSER_PY_CONTENT
}

# --- Script Logic ---
def backup_file(filepath):
    """Creates a timestamped backup of a file."""
    if not os.path.exists(filepath):
        print(f"Warning: File {filepath} not found for backup, will create it.")
        return None
    backup_dir = os.path.join(os.path.dirname(filepath), 'backup')
    os.makedirs(backup_dir, exist_ok=True)
    # Corrected line: Uses datetime now that it's imported
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    backup_path = os.path.join(backup_dir, f"{os.path.basename(filepath)}.{timestamp}.bak")
    shutil.copy2(filepath, backup_path)
    print(f"Backed up {filepath} to {backup_path}")
    return backup_path

def apply_changes():
    """Overwrites files with their corrected content."""
    for filepath, content in FILES_TO_OVERWRITE.items():
        print(f"--- Overwriting {filepath} ---")
        backup_file(filepath)
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                # Use os.linesep for consistency
                f.write(content.strip() + os.linesep)
            print(f"Successfully overwrote {filepath}")
        except Exception as e:
            print(f"Error writing to {filepath}: {e}")

def run_tests():
    """Runs the pytest suite."""
    print("\n--- Running tests ---")
    try:
        result = subprocess.run(["pytest", "-xvs"], capture_output=True, text=True, check=True)
        print("Tests passed successfully!")
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print("--- TEST EXECUTION FAILED ---")
        print("STDOUT:")
        print(e.stdout)
        print("STDERR:")
        print(e.stderr)
        return False

if __name__ == "__main__":
    apply_changes()
    if run_tests():
        print("\n✅ All fixes applied and tests passed. Project state is now clean.")
    else:
        print("\n❌ Script applied, but tests failed. Please review the output.")
