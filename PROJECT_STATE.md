
### `META_PROMPT.md`
###--- START: META_PROMPT.md ---###

# Project State Document

## Meta-Note: The Project Charter**
>
> **!!!WARNING - AI ASSISTANT WILL ALWAYS READ THIS FULL CHARTER AND HOLD IT IN ITS MIND WITH THE HEAVIEST OF WEIGHT!!!**
>
> This document is the single source of truth for the Obsidian Task Manager project. Its purpose is to maintain a complete and up-to-date reflection of the project's state.
>
> **Core Principles:**
> 1.  **Completeness of Code & Roadmap:** This file must always contain the complete, unabridged code and roadmap. No detail is to be omitted or summarized. Updates to the roadmap will be provided as "patch" instructions.
> 2.  **Documentation:** All functions, classes, and methods must have clear, informative docstrings.
> 3.  **Robustness:** The application must incorporate comprehensive error handling and a centralized logging system.
> 4.  **Living Document:** The vision and setup instructions must be kept current.
>
> **Development Workflow:**
> 5.  **Source First:** All code changes will be made directly to the source code files (`.py`, `.yaml`, `.md` etc.).
> 6.  **Patch Style:** The AI assistant will provide code changes as full, corrected functions/classes with instructions to "replace" the corresponding file.
> 7.  **Quality Check & Commit (The Chore):** After each significant feature or fix, the test suite must be run (`pytest -v`). If all tests pass, the `./commit.py` script must be run to sync the `PROJECT_STATE.md` and commit all changes to Git.
> 8. **Shell Command Execution:** All file creation and modification steps will be provided as a single, copy-paste-ready shell command block. This block will use heredoc syntax (e.g., `cat << 'EOF' > filename`) to create or overwrite files, ensuring a seamless terminal workflow.
> 9. **Testing & Testing evolution:** For every new feature, we add a new test. For every bug we fix, we first write a test that fails because of the bug, and then confirm the test passes after the fix is applied.
>
> **Code Quality & Conventions:**
> 10. **Standard Package Structure:** All Python source code for the application must reside within a single package directory inside the `src` folder (e.g., `src/project_name/`). This includes the main CLI entry point, which should be a module within this package (e.g., `src/project_name/cli.py`). No application source files (`.py`) should exist in the project root. This structure must be correctly configured in `pyproject.toml` for proper packaging and installation.
> 11.  **Code Style:** All Python code will adhere to the PEP 8 style guide to ensure consistency and readability.
> 12.  **Commit Messages:** All Git commits will follow the "Conventional Commits" specification (e.g., `feat:`, `fix:`, `docs:`, `style:`, `refactor:`, `test:`, `chore:`). Where AI anticipates a commit it will provide the appropriate specification and message.
> 13. **AI commit awareness:** AI will read the latest commits and ensure they are happy with what has been done before proceeding.
> 14.  **Self Policing AI:** AI will police its own work being sure to test it against this charter. before posting the end result. If it does not pass the charter it is illegal. If the AI feels it needs to deviate it will ask for permission before it does. AI will pay extremely close attention to ensuring existing functionality is not accidentally omitted in patching.
>
>**Changelog & Documentation:**
>Documentation will be kept current with every patch. If functionality is added it will be added to the `DOCS.md` file. If functionality is removed it will be removed from the documentation. AI assistant will not remove functionality without express permission from me. All changes will be documented in detail in `CHANGE_LOG.md.` Updates to `CHANGE_LOG.md` will not be patch based but rather, every change will be appended to the ongoing list. AI assistant is to present this to me in a "append this to the end of `CHANGE_LOG.md`" style. `CHANGE_LOG.md` is the only file that is to be updated in this manner, all the rest will be in a replace this file type manner.

###--- END: META_PROMPT.md ---###
---

### `ROADMAP.md`
###--- START: ROADMAP.md ---###

# Obsidian Task Manager Roadmap

## Phase 0: Project Foundation & Bootstrapping - COMPLETE
-   [x] **Project Structure**
-   [x] **Configuration Management**
-   [x] **initial setup script**
-   [x] **Centralized Logging**
-   [x] **Testing Framework**
-   [x] **File Locking Mechanism**

## Phase 1: The Core Parser & Task Object - COMPLETE
-   [x] **Task Class**
-   [x] **Safe File I/O**
-   [x] **Basic Parsing Logic**

## Phase 2: Attribute & Metadata Parsing - COMPLETE
-   [x] **Task Numbering**
-   [x] **Attribute Parsing**
-   [x] **Sorting Logic**
-   [x] **Testing**

## Phase 3: Status Logic & Projects - COMPLETE
-   [x] **Project Hierarchy**
-   [x] **Virtual Tag Assignment**
-   [x] **Testing**

## Phase 4: The Command-Line Interface (CLI) - COMPLETE
-   [x] **CLI Framework**
-   [x] **Main Process Command**
-   [x] **List/View Command**
-   [x] **Convenience Commands**
-   [x] **Testing**

## Phase 5: Advanced Features & Refinement - IN PROGRESS
-   [x] **Recurrence Logic**
-   [x] **Aliases**
-   [ ] **Constructors**
-   [x] **Backup Mechanism**
-   [x] **Documentation**
-   [x] **Testing**

## Phase 6: Distribution & Installation - COMPLETE
-   [x] **Packaging**
-   [x] **System-wide Command**
-   [x] **Home Directory Default**

###--- END: ROADMAP.md ---###
---


## Git Commit History

The last 20 commits to the repository.

###--- START: GIT_LOG ---###
- d9b47e9 chore: (project): update charter with standard package structure rule (0 seconds ago) <Bryce>
- 6680e11 test: (e2e): update assertion to ignore section markers. also all tests have passed after majoy refactor (2 minutes ago) <Bryce>
- fece928 fix: (build): correct pyproject.toml package discovery (18 minutes ago) <Bryce>
- f7a58ce docs: (readme): create README.md with installation instructions (21 minutes ago) <Bryce>
- b0efa98 feat: (constructors): implement basic attribute inheritance (23 minutes ago) <Bryce>
- 070e4a5 docs: (roadmap): split constructors and aliases for clarity (25 minutes ago) <Bryce>
- c1b8190 fix: (docs): unmark constructors as complete in roadmap (26 minutes ago) <Bryce>
- 2095105 chore: (project): finalize roadmap and clean up charter (49 minutes ago) <Bryce>
- 82422ee docs: create user manual and change log (11 hours ago) <Bryce>
- e5fd56c test: (test): apply definitive date mock pattern to all CLI tests (11 hours ago) <Bryce>
- f7ed3b9 feat: (cli): add init command and backup functionality (11 hours ago) <Bryce>
- e39d6ca fix: (core): fully implement processor logic and fix test failures (11 hours ago) <Bryce>
- 69509ee feat: (core): implement alias and constructor processors (11 hours ago) <Bryce>
- e4f2835 fix: (test): apply correct date mock to recurrence tests (11 hours ago) <Bryce>
- 1f667ec feat: (recurrence): implement advanced recurrence processing (11 hours ago) <Bryce>
- ba0b083 fix: (test): apply correct date mock to parser unit test (12 hours ago) <Bryce>
- 78cafd6 fix: fix(core): resolve import errors from recurrence refactor (12 hours ago) <Bryce>
- ad5cc8b feat: basis for advanced recurrence and fleshed out ghost tasks along with fixing cascading failures from refactor (12 hours ago) <Bryce>
- b1b82ac feat: (core): implement task number recycling (12 hours ago) <Bryce>
- c02cba9 feat: (core): implement task numbering processor (12 hours ago) <Bryce>

###--- END: GIT_LOG ---###
###-- findme <--so i can find this placed

###>>> BRYDO-SYNC-POINT <<<###

### `src/brydo.egg-info/requires.txt`
###--- START: src/brydo.egg-info/requires.txt ---###

PyYAML==6.0.1
click==8.1.7
rich==13.7.1
python-dateutil

[dev]
pytest==8.4.0
pytest-mock==3.14.0

###--- END: src/brydo.egg-info/requires.txt ---###

### `src/otm/cli.py`
###--- START: src/otm/cli.py ---###

#!/usr/bin/env python3
"""
Brydo Task Manager (otm)

A feature-rich, text-file-based task manager.
"""
import click
import os
from otm.core import process_tasks, get_tasks, add_task, complete_task
from otm.display import display_tasks
from otm.logger import setup_logging

setup_logging()

def get_default_filepath():
    """Returns the default todo file path."""
    return os.path.expanduser('~/todo.txt')

BOILERPLATE_CONTENT = """###---todo---###
1 Welcome to brydo!
    This is a sub-task. Complete it to complete the parent task.
x A completed task @done
###---todo end---###
###---ghosts---###
A daily recurring task r:freq=daily
###---ghosts end---###
"""

@click.group()
def cli():
    """Brydo Task Manager."""
    pass

@cli.command()
@click.option('--file', '-f', 'filepath', default=None, help='Path to the todo file.')
@click.option('--backup', is_flag=True, help='Create a .bak backup before processing.')
def process(filepath, backup):
    filepath = filepath or get_default_filepath()
    click.echo(f"Processing {filepath}...")
    process_tasks(todo_filepath=filepath, backup=backup)
    click.echo("✅ Done.")

@cli.command()
@click.option('--file', '-f', 'filepath', default=None, help='Path to the todo file.')
@click.option('--tag', '-t', help='Filter tasks by a specific tag.')
def list(filepath, tag):
    filepath = filepath or get_default_filepath()
    tasks = get_tasks(todo_filepath=filepath, tag_filter=tag)
    display_tasks(tasks)

@cli.command()
@click.argument('description')
@click.option('--file', '-f', 'filepath', default=None, help='Path to the todo file.')
def add(description, filepath):
    filepath = filepath or get_default_filepath()
    add_task(filepath, description)
    click.echo(f"Added task: '{description}'")

@cli.command()
@click.argument('task_number', type=int)
@click.option('--file', '-f', 'filepath', default=None, help='Path to the todo file.')
def done(task_number, filepath):
    filepath = filepath or get_default_filepath()
    complete_task(filepath, task_number)
    click.echo(f"Marked task #{task_number} as done.")

@cli.command()
@click.option('--file', '-f', 'filepath', default=None, help="Path for the new todo file.")
def init(filepath):
    filepath = filepath or get_default_filepath()
    if os.path.exists(filepath):
        click.echo(f"'{filepath}' already exists. No action taken.")
    else:
        os.makedirs(os.path.dirname(filepath) or '.', exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(BOILERPLATE_CONTENT)
        click.echo(f"✅ Created a new file at '{filepath}'.")

if __name__ == '__main__':
    cli()

###--- END: src/otm/cli.py ---###

### `src/otm/composer.py`
###--- START: src/otm/composer.py ---###

# src/composer.py
import logging
from typing import List
from otm.task import Task
logger = logging.getLogger(__name__)
class Composer:
    def compose_lines(self, tasks: List[Task]) -> List[str]:
        lines = []
        for task in tasks:
            lines.append(self._compose_line(task))
        logger.info(f"Composed {len(lines)} lines.")
        return lines
    def _compose_line(self, task: Task) -> str:
        parts = []
        if task.is_completed:
            parts.append("x")
        if task.number is not None:
            parts.append(str(task.number))
        parts.append(task.description)
        if task.tags:
            parts.append(" ".join([f"@{tag}" for tag in task.tags]))
        if task.priority > 0:
            parts.append(f"p:{task.priority}")
        if task.creation_date:
            parts.append(f"c:{task.creation_date.strftime('%Y-%m-%d')}")
        if task.start_date:
            parts.append(f"s:{task.start_date.strftime('%Y-%m-%d')}")
        if task.due_date:
            parts.append(f"d:{task.due_date.strftime('%Y-%m-%d')}")
        line = " ".join(parts)
        indent = "    " * task.indentation_level
        return f"{indent}{line}"

###--- END: src/otm/composer.py ---###

### `src/otm/config.py`
###--- START: src/otm/config.py ---###

# src/config.py
"""
Handles the loading and parsing of the todo.txt file, including all configuration sections.
"""
import logging
import os
import re
import yaml

logger = logging.getLogger(__name__)

class Config:
    """
    Manages the application configuration by parsing the todo.txt file.
    """
    def __init__(self, filepath='todo.txt'):
        self.filepath = filepath
        self.tasks_raw = []
        self.ghosts_raw = []
        self.tags_config = {}
        self.aliases_config = {}
        self.constructors_config = {}
        self.defaults_config = {}

        if not os.path.exists(self.filepath):
            logger.error(f"Configuration file not found at: {self.filepath}")
            raise FileNotFoundError(f"todo.txt not found: {self.filepath}")
        self._load_and_parse_file()

    def _load_and_parse_file(self):
        logger.info(f"Loading and parsing configuration from: {self.filepath}")
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            self.tasks_raw = self._extract_section(content, 'todo')
            self.ghosts_raw = self._extract_section(content, 'ghosts')
            
            tags_content = self._extract_section(content, 'tags', is_yaml=True)
            aliases_content = self._extract_section(content, 'alias', is_yaml=True)
            constructors_content = self._extract_section(content, 'constructers', is_yaml=True)
            defaults_content = self._extract_section(content, 'default values', is_yaml=True)

            if tags_content: self.tags_config = yaml.safe_load('\n'.join(tags_content)) or {}
            if aliases_content: self.aliases_config = yaml.safe_load('\n'.join(aliases_content)) or {}
            if constructors_content: self.constructors_config = yaml.safe_load('\n'.join(constructors_content)) or {}
            if defaults_content: self.defaults_config = yaml.safe_load('\n'.join(defaults_content)) or {}
            
            logger.info("Successfully parsed all configuration sections.")

        except yaml.YAMLError as e:
            logger.error(f"Error parsing YAML content in {self.filepath}: {e}")
        except Exception as e:
            logger.error(f"An unexpected error occurred while reading {self.filepath}: {e}", exc_info=True)

    def _extract_section(self, content, section_name, is_yaml=False):
        pattern = re.compile(
            rf"###---{re.escape(section_name)}---###\n(.*?)\n###---{re.escape(section_name)} end---###", re.DOTALL
        )
        match = pattern.search(content)
        if not match:
            # For ghosts, it's okay if the section doesn't exist.
            if section_name != 'ghosts':
                logger.warning(f"Section '{section_name}' not found in the file.")
            return []
        section_content = match.group(1).strip().split('\n')
        if is_yaml:
            return [line for line in section_content if not line.strip().startswith('#')]
        return section_content

###--- END: src/otm/config.py ---###

### `src/otm/core.py`
###--- START: src/otm/core.py ---###

# src/core.py
"""
Core processing logic for the Brydo Task Manager.
"""
import logging
import sys
import shutil
import os
from typing import List, Optional
from otm.config import Config
from otm.lock import acquire_lock, release_lock
from otm.parser import Parser
from otm.processor import AliasProcessor, ConstructorProcessor, RecurrenceProcessor, NumberingProcessor, ProjectProcessor, StatusProcessor
from otm.sorter import Sorter
from otm.composer import Composer
from otm.file_manager import FileManager
from otm.task import Task

logger = logging.getLogger(__name__)

def _read_and_replace_section(filepath: str, new_lines: List[str], section: str) -> List[str]:
    """
    Reads a file and replaces the content of a specified section.
    Preserves all content outside the section markers.
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            original_lines = f.readlines()
    except FileNotFoundError:
        original_lines = []

    # --- ROBUST MARKER LOGIC ---
    start_marker = f"###---{section}---###"
    end_marker = f"###---{section} end---###"
    stripped_lines = [line.strip() for line in original_lines]

    try:
        start_index = stripped_lines.index(start_marker)
        end_index = stripped_lines.index(end_marker)
    except ValueError:
        logger.warning(f"Section '{section}' not found in {filepath}. Appending content.")
        # Ensure markers have newlines when creating a new section
        return original_lines + [start_marker + '\n'] + [line + '\n' for line in new_lines] + [end_marker + '\n']

    lines_before = original_lines[:start_index + 1]
    lines_after = original_lines[end_index:]
    
    new_lines_with_nl = [line if line.endswith('\n') else line + '\n' for line in new_lines]

    return lines_before + new_lines_with_nl + lines_after

def get_tasks(todo_filepath: str, tag_filter: Optional[str] = None) -> List[Task]:
    config = Config(filepath=todo_filepath)
    parser = Parser()
    tasks = parser.parse_lines(config.tasks_raw, config.ghosts_raw)
    
    processors = [
        AliasProcessor(config.aliases_config),
        ConstructorProcessor(),
        RecurrenceProcessor(),
        NumberingProcessor(),
        ProjectProcessor(),
        StatusProcessor()
    ]
    
    all_tasks = tasks
    for processor in processors:
        if isinstance(processor, RecurrenceProcessor):
            newly_spawned = processor.process(all_tasks)
            all_tasks.extend(newly_spawned)
        else:
            processor.process(all_tasks)

    if tag_filter:
        all_tasks = [task for task in all_tasks if tag_filter in task.tags]
    
    sorter = Sorter()
    return sorter.sort_tasks(all_tasks)

def add_task(todo_filepath: str, description: str):
    try:
        with open(todo_filepath, "r+", encoding="utf-8") as f:
            lines = f.readlines()
            try:
                end_marker = "###---todo end---###"
                stripped_lines = [line.strip() for line in lines]
                end_index = stripped_lines.index(end_marker)
                lines.insert(end_index, f"{description}\n")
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

def process_tasks(todo_filepath, backup=False):
    if not acquire_lock(): sys.exit(1)
    try:
        if backup:
            backup_path = f"{todo_filepath}.bak"
            shutil.copy2(todo_filepath, backup_path)
            logger.info(f"Created backup at {backup_path}")

        processed_tasks = get_tasks(todo_filepath)
        composer = Composer()

        regular_tasks = [task for task in processed_tasks if not task.is_ghost and not task.is_constructor]
        composed_todo_lines = composer.compose_lines(regular_tasks)
        
        final_content = _read_and_replace_section(todo_filepath, composed_todo_lines, 'todo')
        FileManager.atomic_write_raw(todo_filepath, final_content)

    except Exception as e:
        logger.error(f"An unexpected critical error occurred: {e}", exc_info=True)
        release_lock()
        sys.exit(1)
    finally:
        release_lock()

###--- END: src/otm/core.py ---###

### `src/otm/display.py`
###--- START: src/otm/display.py ---###

# src/display.py
"""
Handles the presentation of tasks and other info to the terminal using Rich.
"""
from typing import List
from rich.console import Console
from rich.table import Table
# --- CORRECTED IMPORT ---
from otm.task import Task

console = Console()

def display_tasks(tasks: List[Task]):
    """
    Displays a list of tasks in a Rich table format.
    """
    if not tasks:
        console.print("[yellow]No tasks to display.[/yellow]")
        return

    table = Table(title="Tasks")
    table.add_column("#", justify="right", style="cyan", no_wrap=True)
    table.add_column("Description", style="magenta")
    table.add_column("Tags", justify="left", style="green")

    for task in tasks:
        # Format tags for display
        tags_str = ", ".join([f"@{tag}" for tag in task.tags])
        
        table.add_row(
            str(task.number) if task.number else "-",
            task.description,
            tags_str
        )
    
    console.print(table)

###--- END: src/otm/display.py ---###

### `src/otm/file_manager.py`
###--- START: src/otm/file_manager.py ---###

# src/file_manager.py
"""
Handles safe reading and writing of files.
"""
import os
import logging
from typing import List

logger = logging.getLogger(__name__)

class FileManager:
    """
    Manages atomic file writing to prevent data corruption.
    """
    @staticmethod
    def atomic_write_raw(filepath: str, lines: List[str]):
        """
        Atomically writes a list of lines to a file, preserving them as-is.
        This is for writing back a file that has been read with readlines().
        """
        temp_filepath = f"{filepath}.tmp"
        try:
            with open(temp_filepath, 'w', encoding='utf-8') as f:
                f.writelines(lines)
            
            os.rename(temp_filepath, filepath)
            logger.info(f"Successfully wrote to {filepath}")
        except IOError as e:
            logger.error(f"Failed to write to file {filepath}: {e}")
            if os.path.exists(temp_filepath):
                os.remove(temp_filepath)

    @staticmethod
    def atomic_write(filepath: str, lines: List[str]):
        """
        Atomically writes a list of lines, adding a newline to each.
        This is for writing freshly composed lines.
        """
        temp_filepath = f"{filepath}.tmp"
        try:
            with open(temp_filepath, 'w', encoding='utf-8') as f:
                for line in lines:
                    f.write(f"{line}\n")
            
            os.rename(temp_filepath, filepath)
            logger.info(f"Successfully wrote to {filepath}")
        except IOError as e:
            logger.error(f"Failed to write to file {filepath}: {e}")
            if os.path.exists(temp_filepath):
                os.remove(temp_filepath)

###--- END: src/otm/file_manager.py ---###

### `src/otm/lock.py`
###--- START: src/otm/lock.py ---###

"""
Handles file-based locking to prevent concurrent script execution.
"""
import os
import logging

logger = logging.getLogger(__name__)
LOCK_FILE = ".todo.lock"

def acquire_lock():
    """
    Acquires a lock by creating a .todo.lock file.

    Returns:
        bool: True if the lock was acquired, False otherwise.
    """
    if os.path.exists(LOCK_FILE):
        logger.error("Lock file already exists. Another instance may be running.")
        return False
    try:
        with open(LOCK_FILE, 'w', encoding='utf-8') as f:
            f.write(str(os.getpid()))
        logger.info(f"Lock acquired. PID: {os.getpid()}")
        return True
    except IOError as e:
        logger.error(f"Failed to acquire lock: {e}")
        return False

def release_lock():
    """
    Releases the lock by deleting the .todo.lock file.
    """
    if os.path.exists(LOCK_FILE):
        try:
            os.remove(LOCK_FILE)
            logger.info("Lock released.")
        except IOError as e:
            logger.error(f"Failed to release lock: {e}")

###--- END: src/otm/lock.py ---###

### `src/otm/logger.py`
###--- START: src/otm/logger.py ---###

# src/logger.py
"""
Configures the centralized logging system for the application.
"""
import logging
import sys

def setup_logging():
    """
    Sets up logging to both a file (todo.log) and the console.
    """
    # Create a logger object
    logger = logging.getLogger()
    logger.setLevel(logging.INFO) # Set the lowest level of logging to capture

    # Create a formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # File handler - logs to todo.log
    file_handler = logging.FileHandler('todo.log')
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    # Console handler - logs to stdout
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # Add handlers to the logger
    # Check if handlers have already been added to avoid duplication
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    logging.info("Logging has been setup.")

###--- END: src/otm/logger.py ---###

### `src/otm/parser.py`
###--- START: src/otm/parser.py ---###

# src/parser.py
import logging, re
from typing import List, Optional, Dict
from datetime import datetime, date
from otm.task import Task
logger = logging.getLogger(__name__)
class Parser:
    def parse_lines(self, tasks_raw: List[str], ghosts_raw: List[str] = None) -> List[Task]:
        tasks = self._parse_task_list(tasks_raw, is_ghost=False)
        ghosts = self._parse_task_list(ghosts_raw or [], is_ghost=True)
        all_tasks = tasks + ghosts
        logger.info(f"Parsed {len(tasks)} regular and {len(ghosts)} ghost tasks.")
        return all_tasks
    def _parse_task_list(self, raw_lines: List[str], is_ghost: bool) -> List[Task]:
        tasks, parent_stack = [], []
        for line in raw_lines:
            if not line.strip() or line.strip().startswith('#'): continue
            task = self._parse_line(line, is_ghost=is_ghost)
            while parent_stack and task.indentation_level <= parent_stack[-1].indentation_level:
                parent_stack.pop()
            if parent_stack:
                parent = parent_stack[-1]
                parent.children.append(task); task.parent = parent
            parent_stack.append(task); tasks.append(task)
        return tasks
    def _parse_line(self, raw_line: str, is_ghost: bool = False) -> Task:
        line, indent = raw_line.lstrip(' '), len(raw_line) - len(raw_line.lstrip(' '))
        line, is_constructor = (line[2:].strip(), True) if line.startswith('$ ') else (line, False)
        line, is_completed = (line[2:].strip(), True) if line.startswith('x ') else (line, False)
        num_match = re.match(r'^(\d+)\s', line.strip())
        number = int(num_match.group(1)) if num_match else None
        if num_match: line = line[num_match.end():].strip()
        def extract_date(p, t):
            m = re.search(p, t)
            if not m: return None, t
            try: return datetime.strptime(m.group(1), '%Y-%m-%d').date(), t.replace(m.group(0), '')
            except ValueError: return None, t
        c, line = extract_date(r'\sc:(\d{4}-\d{2}-\d{2})', line)
        d, line = extract_date(r'\sd:(\d{4}-\d{2}-\d{2})', line)
        s, line = extract_date(r'\ss:(\d{4}-\d{2}-\d{2})', line)
        rd, line = extract_date(r'\srd:(\d{4}-\d{2}-\d{2})', line)
        if not c and not is_ghost: c = date.today()
        r_match = re.search(r'\sr:(\S+)', line)
        recurrence = None
        if r_match:
            try: recurrence = dict(i.split("=") for i in r_match.group(1).split(";"))
            except ValueError: recurrence = {"rule": r_match.group(1)}
            line = line.replace(r_match.group(0), '')
        tags = re.findall(r'@(\S+)', line); line = re.sub(r'\s*@\S+', '', line).strip()
        p_match = re.search(r'\sp:(\d+)', line)
        priority = int(p_match.group(1)) if p_match else len(re.search(r'(\s!+)$', line).group(1).replace(" ", "")) if re.search(r'(\s!+)$', line) else 0
        if p_match: line = line.replace(p_match.group(0), '')
        elif re.search(r'(\s!+)$', line): line = line[:re.search(r'(\s!+)$', line).start()]
        return Task(raw_line=raw_line, description=line.strip(), is_completed=is_completed, indentation_level=indent // 4, number=number, creation_date=c, due_date=d, start_date=s, is_ghost=is_ghost, recurrence=recurrence, next_recurrence_date=rd, tags=tags, priority=priority, is_constructor=is_constructor)

###--- END: src/otm/parser.py ---###

### `src/otm/processor.py`
###--- START: src/otm/processor.py ---###

# src/processor.py
import logging, re
from typing import List, Dict
from datetime import date, datetime, time, timedelta
from dateutil.rrule import rrulestr
from otm.task import Task
logger = logging.getLogger(__name__)
class AliasProcessor:
    def __init__(self, aliases: Dict):
        self.aliases = aliases.get('aliases', []) if aliases else []
        self.alias_map = {k: v for d in self.aliases for k, v in d.items()} if self.aliases else {}
    def process(self, tasks: List[Task]):
        if not self.alias_map: return
        for task in tasks:
            if task.recurrence and isinstance(task.recurrence, dict) and task.recurrence.get("rule") in self.alias_map:
                key, exp = task.recurrence.get("rule"), self.alias_map[task.recurrence.get("rule")]
                try: task.recurrence = dict(i.split("=") for i in exp.split(";"))
                except ValueError: logger.warning(f"Invalid alias expansion: '{exp}'")
class ConstructorProcessor:
    def process(self, tasks: List[Task]):
        for const in [t for t in tasks if t.is_constructor]:
            for child in const.children:
                for tag in const.tags:
                    if tag not in child.tags: child.tags.append(tag)
                if const.recurrence and not child.recurrence:
                    child.recurrence = const.recurrence.copy()
class RecurrenceProcessor:
    def process(self, tasks: List[Task]) -> List[Task]:
        new_tasks, today = [], date.today()
        for ghost in [t for t in tasks if t.is_ghost and not t.is_completed]:
            if not ghost.next_recurrence_date: self._set_initial_date(ghost)
            if ghost.next_recurrence_date and ghost.next_recurrence_date <= today:
                last_due = ghost.next_recurrence_date
                while last_due <= today:
                    new_tasks.append(self._spawn(ghost, due_date=last_due))
                    next_due = self._calc_next(ghost, from_date=last_due)
                    if next_due == last_due: break
                    last_due = next_due
                ghost.next_recurrence_date = last_due
        return new_tasks
    def _spawn(self, ghost: Task, due_date: date) -> Task:
        return Task(raw_line=ghost.description, description=ghost.description, priority=ghost.priority, tags=ghost.tags.copy(), due_date=due_date, is_ghost=False)
    def _set_initial_date(self, ghost: Task):
        ghost.next_recurrence_date = self._calc_next(ghost, from_date=date.today())
    def _calc_next(self, ghost: Task, from_date: date) -> date:
        if not ghost.recurrence: return from_date + timedelta(days=9999)
        rule_str = f"DTSTART:{from_date.strftime('%Y%m%d')}\nRRULE:{';'.join([f'{k.upper()}={v}' for k, v in ghost.recurrence.items()])}"
        try:
            next_dt = rrulestr(rule_str, ignoretz=True).after(datetime.combine(from_date, time(0, 0)))
            return next_dt.date() if next_dt else from_date
        except Exception: return from_date
class NumberingProcessor:
    def process(self, tasks: List[Task]):
        used, num = {t.number for t in tasks if t.number}, 1
        for task in tasks:
            if not task.number and not task.is_ghost and not task.is_constructor:
                while num in used: num += 1
                # --- CORRECTED LINES ---
                task.number = num
                used.add(num)
class ProjectProcessor:
    def process(self, tasks: List[Task]):
        for task in tasks:
            # A project is blocked if it has any uncompleted children
            if task.children and any(not c.is_completed for c in task.children):
                if "@@blocked" not in task.virtual_tags: task.virtual_tags.append("@@blocked")
            # A task is blocking if it's an uncompleted child of a parent (that isn't a constructor)
            if task.parent and not task.is_completed and not task.parent.is_constructor:
                if "@@blocking" not in task.virtual_tags: task.virtual_tags.append("@@blocking")
class StatusProcessor:
    def process(self, tasks: List[Task]):
        today = date.today()
        for task in tasks:
            if task.due_date:
                if task.due_date < today: task.virtual_tags.append("@@overdue")
                elif task.due_date == today: task.virtual_tags.append("@@due")
                else: task.virtual_tags.append("@@upcoming")
            if task.start_date and task.start_date > today: task.virtual_tags.append("@@notyet")
            # Remove prefix from description and add virtual tag
            if task.description.startswith('w '):
                task.virtual_tags.append("@@waiting")
                task.description = task.description[2:]
            if task.description.startswith('n '):
                task.virtual_tags.append("@@no")
                task.description = task.description[2:]

###--- END: src/otm/processor.py ---###

### `src/otm/sorter.py`
###--- START: src/otm/sorter.py ---###

# src/sorter.py
"""
Contains the Sorter class for ordering tasks.
"""
import logging
from typing import List
from datetime import date
# --- CORRECTED IMPORT ---
from otm.task import Task

logger = logging.getLogger(__name__)

class Sorter:
    """
    Sorts a list of Task objects based on a defined set of rules.
    """
    def sort_tasks(self, tasks: List[Task]) -> List[Task]:
        """
        Sorts tasks by priority (desc), due date (asc), and creation date (asc).
        """
        logger.info("Sorting tasks...")
        sorted_list = sorted(
            tasks,
            key=lambda t: (
                -t.priority,
                t.due_date or date.max,
                t.creation_date or date.max,
                t.number if t.number is not None else float('inf')
            )
        )
        logger.info("Tasks sorted successfully.")
        return sorted_list

###--- END: src/otm/sorter.py ---###

### `src/otm/task.py`
###--- START: src/otm/task.py ---###

# src/task.py
"""
Defines the Task class, which represents a single to-do item.
"""
from dataclasses import dataclass, field
from datetime import date
from typing import Optional, List, Dict

@dataclass
class Task:
    raw_line: str
    description: str
    number: Optional[int] = None
    is_completed: bool = False
    priority: int = 0
    creation_date: Optional[date] = None
    due_date: Optional[date] = None
    start_date: Optional[date] = None
    tags: List[str] = field(default_factory=list)
    virtual_tags: List[str] = field(default_factory=list)
    
    is_ghost: bool = False
    recurrence: Optional[Dict[str, str]] = None
    next_recurrence_date: Optional[date] = None

    indentation_level: int = 0
    parent: Optional['Task'] = None
    children: List['Task'] = field(default_factory=list)

    # --- NEW: Flag to identify a constructor task ---
    is_constructor: bool = False

    def __repr__(self):
        num = f"#{self.number}" if self.number else ""
        status = "[x]" if self.is_completed else "[ ]"
        prefix = "GHOST " if self.is_ghost else ""
        constructor_prefix = "CONSTRUCTOR " if self.is_constructor else ""
        return f"<Task {constructor_prefix}{prefix}{status}{num} '{self.description[:30]}...'>"

###--- END: src/otm/task.py ---###


### `README.md`
###--- START: README.md ---###

# Brydo (bd) - A Text-File-Based Task Manager

Brydo is a powerful, text-file-based task manager that runs in your terminal. It uses a simple, human-readable `todo.txt` file to manage your tasks, projects, and recurring items, enhancing it with powerful automation features.

## Core Philosophy

-   **Text-File First**: Your `~/todo.txt` file is the single source of truth.
-   **CLI as an Enhancer**: The `bd` command-line tool processes, views, and interacts with your tasks.
-   **Automation**: The tool automatically handles numbering, status updates, recurrence, and more.

For detailed documentation on syntax and advanced features, please see `DOCS.md`.

## Installation

To install `brydo` and make the `bd` command available system-wide, ensure you have Python and pip installed.

1.  **Clone the repository:**
    ```sh
    git clone <your-repo-url>
    cd brydo
    ```

2.  **Install the package:**
    From the root of the project directory, run the pip install command. This will handle all dependencies and set up the `bd` command.
    ```sh
    pip install .
    ```

## Basic Usage

Once installed, you can use the `bd` command from any directory. It will automatically find and process your `~/todo.txt` file.

-   **Process your file:** (Apply all rules, sort, and update)
    ```sh
    bd process
    ```

-   **List all tasks:**
    ```sh
    bd list
    ```

-   **Add a new task:**
    ```sh
    bd add "My new task @work"
    ```

-   **Complete a task:**
    ```sh
    bd done 3
    ```

###--- END: README.md ---###


### `tests/test_constructors.py`
###--- START: tests/test_constructors.py ---###

from otm.parser import Parser
from otm.processor import ConstructorProcessor
def test_constructor_applies_attributes_to_children():
    raw_lines = [
        "$ Weekly review r:freq=weekly @review",
        "    1. Prep document",
        "    2. Email team for agenda items"
    ]
    parser = Parser()
    tasks = parser.parse_lines(raw_lines)
    processor = ConstructorProcessor()
    processor.process(tasks)
    child1, child2 = tasks[1], tasks[2]
    assert "review" in child1.tags
    assert child1.recurrence and child1.recurrence.get("freq") == "weekly"
    assert "review" in child2.tags
    assert child2.recurrence and child2.recurrence.get("freq") == "weekly"

###--- END: tests/test_constructors.py ---###


### `src/brydo.egg-info/PKG-INFO`
###--- START: src/brydo.egg-info/PKG-INFO ---###

Metadata-Version: 2.4
Name: brydo
Version: 0.2.0
Summary: A feature-rich, text-file-based task manager.
Requires-Dist: PyYAML==6.0.1
Requires-Dist: click==8.1.7
Requires-Dist: rich==13.7.1
Requires-Dist: python-dateutil
Provides-Extra: dev
Requires-Dist: pytest==8.4.0; extra == "dev"
Requires-Dist: pytest-mock==3.14.0; extra == "dev"

###--- END: src/brydo.egg-info/PKG-INFO ---###

### `src/brydo.egg-info/SOURCES.txt`
###--- START: src/brydo.egg-info/SOURCES.txt ---###

README.md
pyproject.toml
src/brydo.egg-info/PKG-INFO
src/brydo.egg-info/SOURCES.txt
src/brydo.egg-info/dependency_links.txt
src/brydo.egg-info/entry_points.txt
src/brydo.egg-info/requires.txt
src/brydo.egg-info/top_level.txt
tests/test_advanced_features.py
tests/test_cli.py
tests/test_composer.py
tests/test_config.py
tests/test_constructors.py
tests/test_end_to_end.py
tests/test_lock.py
tests/test_numbering_processor.py
tests/test_parser.py
tests/test_parser_attributes.py
tests/test_projects.py
tests/test_recurrence.py
tests/test_sorter.py
tests/test_status_processor.py
tests/test_task.py

###--- END: src/brydo.egg-info/SOURCES.txt ---###

### `src/brydo.egg-info/dependency_links.txt`
###--- START: src/brydo.egg-info/dependency_links.txt ---###



###--- END: src/brydo.egg-info/dependency_links.txt ---###

### `src/brydo.egg-info/entry_points.txt`
###--- START: src/brydo.egg-info/entry_points.txt ---###

[console_scripts]
bd = otm:cli

###--- END: src/brydo.egg-info/entry_points.txt ---###

### `src/brydo.egg-info/top_level.txt`
###--- START: src/brydo.egg-info/top_level.txt ---###



###--- END: src/brydo.egg-info/top_level.txt ---###


### `CHANGE_LOG.md`
###--- START: CHANGE_LOG.md ---###

# Change Log

All notable changes to this project will be documented in this file.

---
### [0.1.0] - 2025-08-20

#### Added
-   **Core Engine**: Full pipeline for parsing, processing, sorting, composing, and writing tasks from a `todo.txt` file.
-   **Task Model**: Tasks are represented as structured objects with attributes for priority, dates, tags, and project hierarchy.
-   **Processors**:
    -   `NumberingProcessor`: Assigns and recycles the lowest available numbers to new tasks.
    -   `ProjectProcessor`: Establishes parent-child relationships and applies `@@blocked`/`@@blocking` statuses.
    -   `StatusProcessor`: Assigns date-based (`@@due`, `@@overdue`) and prefix-based (`@@waiting`, `@@no`) virtual tags.
    -   `RecurrenceProcessor`: Handles `r:key=value` rules for ghost tasks, automatically calculating the next occurrence and spawning new tasks.
    -   `AliasProcessor`: Expands recurrence aliases.
-   **CLI (`click`)**:
    -   `process`: Runs the full processing pipeline. Supports `--backup` flag.
    -   `list`: Displays tasks in a `rich` table. Supports `--tag` filtering.
    -   `add`: Adds a new task.
    -   `done`: Marks a task as complete by its number.
    -   `init`: Creates a boilerplate `todo.txt` file.
-   **Safe Operations**:
    -   Uses a `.todo.lock` file to prevent concurrent runs.
    -   Uses atomic writes to prevent data corruption.
-   **Testing (`pytest`)**: Comprehensive test suite covering all core logic, processors, and CLI commands.

#### Fixed
-   Resolved a persistent `TypeError` related to mocking the C-implemented `datetime.date` object by applying a robust patching pattern consistently across the test suite.
-   Corrected numerous logical errors in tests and the core application revealed by the TDD process.

###--- END: CHANGE_LOG.md ---###

### `DOCS.md`
###--- START: DOCS.md ---###

# Brydo (otm) Documentation

Brydo is a powerful, text-file-based task manager that runs in your terminal. It uses a simple, human-readable `todo.txt` file to manage your tasks, projects, and recurring items.

## Core Philosophy

-   **Text-File First**: Your `todo.txt` is the single source of truth. You can edit it directly at any time.
-   **CLI as an Enhancer**: The `otm` command-line tool is a lens for processing, viewing, and quickly interacting with your tasks.
-   **Automation**: The tool automatically handles task numbering, date stamping, status updates, and recurrence, keeping your list clean and organized.

## Commands

All commands are run via the main `otm.py` script.

### `process`

This is the main command that runs the full processing pipeline on your file.

**Usage:** `python otm.py process [OPTIONS]`

-   It reads all tasks and ghosts.
-   It applies all rules (aliases, constructors, recurrence, numbering, statuses).
-   It sorts the tasks by priority, due date, and creation date.
-   It writes the updated and formatted tasks back to your `todo.txt` file.

**Options:**
-   `--file, -f TEXT`: Specify the path to your todo file (default: `todo.txt`).
-   `--backup`: Creates a `todo.txt.bak` backup before making any changes.

---
### `list`

Displays your tasks in a clean table format without modifying the file.

**Usage:** `python otm.py list [OPTIONS]`

**Options:**
-   `--file, -f TEXT`: Specify the path to your todo file.
-   `--tag TEXT`: Filter the list to show only tasks with a specific tag.

---
### `add`

Quickly adds a new task to your list.

**Usage:** `python otm.py add "DESCRIPTION"`

-   The `DESCRIPTION` is the full text of your task, including any tags (`@tag`) or priorities (`p:5`).

---
### `done`

Marks an existing task as complete.

**Usage:** `python otm.py done TASK_NUMBER`

-   Finds the task with the given `TASK_NUMBER` and marks it as complete (`x `).

---
### `init`

Creates a new, boilerplate `todo.txt` file if one doesn't exist.

**Usage:** `python otm.py init`

-   This is useful for starting a new project or setting up `brydo` for the first time.

###--- END: DOCS.md ---###


### `tests/test_advanced_features.py`
###--- START: tests/test_advanced_features.py ---###

from otm.parser import Parser
from otm.processor import AliasProcessor
def test_alias_expansion():
    tasks = Parser().parse_lines(["A task with an alias r:fortnightly"])
    processor = AliasProcessor({"aliases": [{"fortnightly": "freq=weekly;interval=2"}]})
    processor.process(tasks)
    task = tasks[0]
    assert isinstance(task.recurrence, dict)
    assert task.recurrence.get("freq") == "weekly"
    assert task.recurrence.get("interval") == "2"

###--- END: tests/test_advanced_features.py ---###


### `tests/test_recurrence.py`
###--- START: tests/test_recurrence.py ---###

"""
Tests for advanced recurrence parsing and processing.
"""
from datetime import date
from otm.parser import Parser
from otm.processor import RecurrenceProcessor
from otm.task import Task

def test_recurrence_spawning_and_updating(mocker):
    # ROBUST MOCKING PATTERN
    today = date(2025, 8, 20)
    mocked_date = mocker.patch('otm.processor.date')
    mocked_date.today.return_value = today

    ghost_task = Task(raw_line="Clean kitchen r:freq=weekly;byday=FR", description="Clean kitchen", is_ghost=True, recurrence={"freq": "weekly", "byday": "FR"}, next_recurrence_date=date(2025, 8, 15))
    processor = RecurrenceProcessor()
    new_tasks = processor.process([ghost_task])
    assert len(new_tasks) == 1
    assert ghost_task.next_recurrence_date == date(2025, 8, 22)

###--- END: tests/test_recurrence.py ---###


### `tests/test_numbering_processor.py`
###--- START: tests/test_numbering_processor.py ---###

"""
Tests for the NumberingProcessor.
"""
from otm.task import Task
from otm.processor import NumberingProcessor

def test_number_recycling():
    tasks = [
        Task(raw_line="task 1", description="task 1", number=1),
        Task(raw_line="task 2", description="task 2", number=2),
        Task(raw_line="task 4", description="task 4", number=4), # Gap at 3
        Task(raw_line="new task A", description="new task A"),
        Task(raw_line="new task B", description="new task B"),
    ]
    processor = NumberingProcessor()
    processor.process(tasks)
    task_a = next(t for t in tasks if t.description == "new task A")
    task_b = next(t for t in tasks if t.description == "new task B")
    assert task_a.number == 3
    assert task_b.number == 5

###--- END: tests/test_numbering_processor.py ---###


### `src/core.py`
###--- START: src/core.py ---###

# src/core.py
"""
Core processing logic for the Brydo Task Manager.
"""
import logging
import sys
import shutil
from typing import List, Optional
from src.config import Config
from src.lock import acquire_lock, release_lock
from src.parser import Parser
from src.processor import AliasProcessor, ConstructorProcessor, RecurrenceProcessor, NumberingProcessor, ProjectProcessor, StatusProcessor
from src.sorter import Sorter
from src.composer import Composer
from src.file_manager import FileManager
from src.task import Task

logger = logging.getLogger(__name__)

def get_tasks(todo_filepath: str, tag_filter: Optional[str] = None) -> List[Task]:
    # ... (this function remains the same)
    config = Config(filepath=todo_filepath)
    parser = Parser()
    tasks = parser.parse_lines(config.tasks_raw, config.ghosts_raw)
    alias_processor = AliasProcessor(config.aliases_config)
    alias_processor.process(tasks)
    constructor_processor = ConstructorProcessor()
    constructor_processor.process(tasks)
    recurrence_processor = RecurrenceProcessor()
    newly_spawned_tasks = recurrence_processor.process(tasks)
    all_tasks = tasks + newly_spawned_tasks
    numbering_processor = NumberingProcessor()
    numbering_processor.process(all_tasks)
    project_processor = ProjectProcessor()
    project_processor.process(all_tasks)
    status_processor = StatusProcessor()
    status_processor.process(all_tasks)
    if tag_filter:
        all_tasks = [task for task in all_tasks if tag_filter in task.tags]
    sorter = Sorter()
    return sorter.sort_tasks(all_tasks)

def add_task(todo_filepath: str, description: str):
    # ... (this function remains the same)
    try:
        with open(todo_filepath, "r+", encoding="utf-8") as f:
            lines = f.readlines()
            try:
                end_index = lines.index("###---todo end---###\n")
                lines.insert(end_index, f"{description}\n")
            except ValueError:
                return
            f.seek(0)
            f.writelines(lines)
    except FileNotFoundError:
        logger.error(f"File not found: {todo_filepath}")

def complete_task(todo_filepath: str, task_number: int):
    # ... (this function remains the same)
    tasks = get_tasks(todo_filepath=todo_filepath)
    task_to_complete = next((task for task in tasks if task.number == task_number), None)
    if not task_to_complete: return
    task_to_complete.is_completed = True
    sorter = Sorter()
    sorted_tasks = sorter.sort_tasks(tasks)
    composer = Composer()
    composed_lines = composer.compose_lines(sorted_tasks)
    FileManager.atomic_write(todo_filepath, composed_lines)
    logger.info(f"Task {task_number} marked as complete.")

def process_tasks(todo_filepath='todo.txt', backup=False):
    """
    The main processing pipeline for the application.
    """
    if not acquire_lock(): sys.exit(1)
    try:
        if backup:
            backup_path = f"{todo_filepath}.bak"
            shutil.copy2(todo_filepath, backup_path)
            logger.info(f"Created backup at {backup_path}")

        tasks_to_process = get_tasks(todo_filepath)
        composer = Composer()
        regular_tasks = [task for task in tasks_to_process if not task.is_ghost]
        composed_lines = composer.compose_lines(regular_tasks)
        FileManager.atomic_write(todo_filepath, composed_lines)
    except Exception as e:
        logger.error(f"An unexpected critical error occurred: {e}", exc_info=True)
        release_lock()
        sys.exit(1)
    finally:
        release_lock()

###--- END: src/core.py ---###

### `src/display.py`
###--- START: src/display.py ---###

# src/display.py
"""
Handles the presentation of tasks and other info to the terminal using Rich.
"""
from typing import List
from rich.console import Console
from rich.table import Table
from src.task import Task

console = Console()

def display_tasks(tasks: List[Task]):
    """
    Displays a list of tasks in a Rich table format.
    """
    if not tasks:
        console.print("[yellow]No tasks to display.[/yellow]")
        return

    table = Table(title="Tasks")
    table.add_column("#", justify="right", style="cyan", no_wrap=True)
    table.add_column("Description", style="magenta")
    table.add_column("Tags", justify="left", style="green")

    for task in tasks:
        # Format tags for display
        tags_str = ", ".join([f"@{tag}" for tag in task.tags])
        
        table.add_row(
            str(task.number) if task.number else "-",
            task.description,
            tags_str
        )
    
    console.print(table)

###--- END: src/display.py ---###

### `tests/test_cli.py`
###--- START: tests/test_cli.py ---###

"""
Tests for the command-line interface.
"""
from datetime import date
from click.testing import CliRunner
from otm.cli import cli
import os
import pytest

@pytest.fixture(autouse=True)
def mock_home_dir(mocker, tmp_path):
    """Mocks os.path.expanduser to use the test's temp directory."""
    def mock_expanduser(path):
        if path.startswith('~'):
            return os.path.join(tmp_path, path[2:])
        return path
    mocker.patch('otm.cli.os.path.expanduser', side_effect=mock_expanduser)
    return tmp_path

def test_init_command(tmp_path):
    runner = CliRunner()
    # With the refactor, this now correctly uses the mocked home dir
    result = runner.invoke(cli, ['init'])
    assert result.exit_code == 0
    assert "Created a new file" in result.output
    assert os.path.exists(tmp_path / 'todo.txt')
    result_rerun = runner.invoke(cli, ['init'])
    assert "already exists" in result_rerun.output

def test_process_command(tmp_path, mocker):
    # ROBUST MOCKING PATTERN
    mock_today = date(2025, 8, 20)
    mocked_date = mocker.patch('otm.parser.date')
    mocked_date.today.return_value = mock_today

    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("###---todo---###\na task\n###---todo end---###")
    runner = CliRunner()
    result = runner.invoke(cli, ['process', '--file', str(todo_file)])
    assert result.exit_code == 0
    updated_content = todo_file.read_text()
    assert "1 a task" in updated_content

def test_done_command(tmp_path, mocker):
    # ROBUST MOCKING PATTERN
    mock_today = date(2025, 8, 20)
    mocked_parser_date = mocker.patch('otm.parser.date')
    mocked_parser_date.today.return_value = mock_today
    mocked_processor_date = mocker.patch('otm.processor.date')
    mocked_processor_date.today.return_value = mock_today
    
    todo_file = tmp_path / "todo.txt"
    todo_file.write_text("###---todo---###\nan existing task\n###---todo end---###\n")
    runner = CliRunner()
    runner.invoke(cli, ['process', '--file', str(todo_file)])
    
    result = runner.invoke(cli, ['done', '1', '--file', str(todo_file)])
    assert result.exit_code == 0
    updated_content = todo_file.read_text()
    assert "x 1 an existing task" in updated_content

###--- END: tests/test_cli.py ---###


### `tests/test_status_processor.py`
###--- START: tests/test_status_processor.py ---###

"""
Tests for the StatusProcessor class.
"""
from datetime import date, timedelta
from otm.task import Task
from otm.processor import StatusProcessor

def test_date_based_statuses():
    today = date.today()
    overdue_task = Task(raw_line="overdue", description="overdue", due_date=today - timedelta(days=1))
    processor = StatusProcessor()
    processor.process([overdue_task])
    assert "@@overdue" in overdue_task.virtual_tags

###--- END: tests/test_status_processor.py ---###


### `src/processor.py`
###--- START: src/processor.py ---###

# src/processor.py
"""
Contains Processors that apply logic and transformations to a list of tasks.
"""
import logging
import re
from typing import List, Dict
from datetime import date, datetime, time, timedelta
from dateutil.rrule import rrulestr
from src.task import Task

logger = logging.getLogger(__name__)

class AliasProcessor:
    """
    Expands aliases in tasks.
    """
    def __init__(self, aliases: Dict):
        self.aliases = aliases.get('aliases', []) if aliases else []
        self.alias_map = {k: v for d in self.aliases for k, v in d.items()} if self.aliases else {}

    def process(self, tasks: List[Task]):
        if not self.alias_map:
            return
        logger.info("Applying aliases...")
        for task in tasks:
            # An alias might be on a ghost or a constructor
            if task.recurrence and isinstance(task.recurrence, dict) and task.recurrence.get("rule") in self.alias_map:
                rule_key = task.recurrence.get("rule")
                expansion = self.alias_map[rule_key]
                logger.info(f"Expanding alias '{rule_key}' to '{expansion}' for task '{task.description}'")
                try:
                    # Replace the simple rule with the expanded key-value pairs
                    task.recurrence = dict(item.split("=") for item in expansion.split(";"))
                except ValueError:
                    logger.warning(f"Invalid alias expansion format: '{expansion}'")

class ConstructorProcessor:
    """
    Finds constructor tasks and applies their attributes to their children.
    """
    def process(self, tasks: List[Task]):
        logger.info("Applying constructors...")
        constructors = [task for task in tasks if task.is_constructor]
        
        for constructor in constructors:
            logger.info(f"Processing constructor: '{constructor.description}'")
            for child in constructor.children:
                logger.debug(f"Applying attributes to child: '{child.description}'")
                # Inherit tags (avoiding duplicates)
                for tag in constructor.tags:
                    if tag not in child.tags:
                        child.tags.append(tag)
                
                # Inherit recurrence, but only if the child doesn't have its own
                if constructor.recurrence and not child.recurrence:
                    child.recurrence = constructor.recurrence.copy()


class RecurrenceProcessor:
    """
    Handles spawning of new tasks based on advanced recurrence rules.
    """
    def process(self, tasks: List[Task]) -> List[Task]:
        logger.info("Processing recurring tasks...")
        newly_spawned_tasks = []
        today = date.today()
        ghost_tasks = [task for task in tasks if task.is_ghost and not task.is_completed]

        for ghost in ghost_tasks:
            if ghost.next_recurrence_date is None:
                self._set_initial_recurrence_date(ghost)
            
            if ghost.next_recurrence_date and ghost.next_recurrence_date <= today:
                last_due = ghost.next_recurrence_date
                while last_due <= today:
                    new_task = self._spawn_task(ghost, due_date=last_due)
                    newly_spawned_tasks.append(new_task)
                    next_due = self._calculate_next_occurrence(ghost, from_date=last_due)
                    if next_due == last_due:
                        logger.error(f"Recurrence rule for '{ghost.description}' is not advancing.")
                        break
                    last_due = next_due
                ghost.next_recurrence_date = last_due
        return newly_spawned_tasks

    def _spawn_task(self, ghost: Task, due_date: date) -> Task:
        return Task(
            raw_line=ghost.description, description=ghost.description,
            priority=ghost.priority, tags=ghost.tags.copy(),
            due_date=due_date, is_ghost=False
        )

    def _set_initial_recurrence_date(self, ghost: Task):
        ghost.next_recurrence_date = self._calculate_next_occurrence(ghost, from_date=date.today())
        logger.info(f"Set initial recurrence date for '{ghost.description}' to {ghost.next_recurrence_date}")

    def _calculate_next_occurrence(self, ghost: Task, from_date: date) -> date:
        if not ghost.recurrence:
            return from_date + timedelta(days=9999)
        
        rule_parts = [f"{k.upper()}={v}" for k, v in ghost.recurrence.items()]
        rule_str = f"DTSTART:{from_date.strftime('%Y%m%d')}\nRRULE:{';'.join(rule_parts)}"
        
        try:
            rule = rrulestr(rule_str, ignoretz=True)
            next_dt = rule.after(datetime.combine(from_date, time(0, 0)))
            return next_dt.date() if next_dt else from_date
        except Exception as e:
            logger.error(f"Could not parse recurrence rule for '{ghost.description}': {e}")
            return from_date

class NumberingProcessor:
    def process(self, tasks: List[Task]):
        logger.info("Assigning numbers to new tasks...")
        used_numbers = {task.number for task in tasks if task.number is not None}
        next_number = 1
        for task in tasks:
            if task.number is None and not task.is_ghost and not task.is_constructor: # Don't number ghosts or constructors
                while next_number in used_numbers:
                    next_number += 1
                task.number = next_number
                used_numbers.add(next_number)

class ProjectProcessor:
    def process(self, tasks: List[Task]):
        logger.info("Applying project blocking statuses...")
        for task in tasks:
            if task.children and any(not child.is_completed for child in task.children):
                if "@@blocked" not in task.virtual_tags: task.virtual_tags.append("@@blocked")
            if task.parent and not task.is_completed and not task.parent.is_constructor:
                if "@@blocking" not in task.virtual_tags: task.virtual_tags.append("@@blocking")

class StatusProcessor:
    def process(self, tasks: List[Task]):
        logger.info("Applying virtual status tags...")
        today = date.today()
        for task in tasks:
            if task.due_date:
                if task.due_date < today: task.virtual_tags.append("@@overdue")
                elif task.due_date == today: task.virtual_tags.append("@@due")
                else: task.virtual_tags.append("@@upcoming")
            if task.start_date and task.start_date > today: task.virtual_tags.append("@@notyet")
            raw_stripped = task.raw_line.lstrip()
            if raw_stripped.startswith('w '):
                task.virtual_tags.append("@@waiting")
                if task.description.startswith('w '): task.description = task.description[2:].lstrip()
            if raw_stripped.startswith('n '):
                task.virtual_tags.append("@@no")
                if task.description.startswith('n '): task.description = task.description[2:].lstrip()

###--- END: src/processor.py ---###

### `tests/test_projects.py`
###--- START: tests/test_projects.py ---###

"""
Tests for project hierarchy parsing and status processing.
"""
from otm.parser import Parser
from otm.processor import ProjectProcessor

def test_project_hierarchy_parsing():
    raw_lines = ["1 Project A", "    1.1 Subtask 1"]
    tasks = Parser().parse_lines(raw_lines)
    project_a = tasks[0]
    subtask_1 = tasks[1]
    assert len(project_a.children) == 1
    assert subtask_1.parent == project_a

###--- END: tests/test_projects.py ---###


### `src/main.py`
###--- START: src/main.py ---###

#!/usr/bin/env python3
"""
Brydo Task Manager (otm)

Main entry point for the command-line interface.
"""
import logging
import sys
import os
from src.logger import setup_logging
from src.config import Config
from src.lock import acquire_lock, release_lock
from src.parser import Parser
from src.processor import ProjectProcessor, StatusProcessor # Import the new processor
from src.sorter import Sorter
from src.composer import Composer
from src.file_manager import FileManager

def main(todo_filepath='todo.txt'):
    """
    Main function to run the application.
    """
    setup_logging()
    logger = logging.getLogger(__name__)

    if not acquire_lock():
        sys.exit(1)

    try:
        logger.info(f"Application starting for {todo_filepath}...")
        
        config = Config(filepath=todo_filepath)
        parser = Parser()
        tasks = parser.parse_lines(config.tasks_raw)

        # Apply processing logic in order
        project_processor = ProjectProcessor()
        project_processor.process(tasks)
        
        status_processor = StatusProcessor()
        status_processor.process(tasks)

        sorter = Sorter()
        sorted_tasks = sorter.sort_tasks(tasks)
        
        composer = Composer()
        composed_lines = composer.compose_lines(sorted_tasks)
        
        FileManager.atomic_write(todo_filepath, composed_lines)

        logger.info("Processing complete. File has been updated.")

    except FileNotFoundError as e:
        logger.error(f"Critical error: {e}")
        release_lock()
        sys.exit(1)
    except Exception as e:
        logger.error(f"An unexpected critical error occurred: {e}", exc_info=True)
        release_lock()
        sys.exit(1)
    finally:
        release_lock()


if __name__ == "__main__":
    main()

###--- END: src/main.py ---###

### `tests/test_end_to_end.py`
###--- START: tests/test_end_to_end.py ---###

"""
End-to-end test for the main application workflow.
"""
import os
from datetime import date
from otm.core import process_tasks

def test_full_process_run(tmp_path, mocker):
    # ROBUST MOCKING PATTERN
    mock_today = date(2025, 8, 20)
    mocked_date = mocker.patch('otm.parser.date')
    mocked_date.today.return_value = mock_today

    todo_filepath = tmp_path / "todo.txt"
    initial_content = [
        "###---todo---###",
        "task with priority p:1",
        "a simple task with no attributes",
        "task with a due date d:2025-08-25",
        "a higher priority task p:5",
        "###---todo end---###"
    ]
    todo_filepath.write_text("\n".join(initial_content), encoding='utf-8')
    
    process_tasks(todo_filepath=str(todo_filepath))
    
    final_content_lines = todo_filepath.read_text(encoding='utf-8').strip().split('\n')
    
    # --- CORRECTED ASSERTION ---
    # Filter out the section markers so we only test the task content.
    task_lines_only = [
        line for line in final_content_lines
        if line not in ["###---todo---###", "###---todo end---###"]
    ]
    
    expected_content = [
        "4 a higher priority task p:5 c:2025-08-20",
        "1 task with priority p:1 c:2025-08-20",
        "3 task with a due date c:2025-08-20 d:2025-08-25",
        "2 a simple task with no attributes c:2025-08-20",
    ]
    assert set(task_lines_only) == set(expected_content)

###--- END: tests/test_end_to_end.py ---###


###--- START: CODE ---###
---
### `tests/test_composer.py`
###--- START: tests/test_composer.py ---###

"""
Tests for the Composer class in otm/composer.py.
"""
from datetime import date
from otm.task import Task
from otm.composer import Composer

def test_compose_line():
    task = Task(raw_line="", description="A complex task", is_completed=True, number=42, tags=["tagged", "important"], priority=10, creation_date=date(2025, 8, 1), start_date=date(2025, 8, 20), due_date=date(2025, 8, 27), indentation_level=1)
    composer = Composer()
    composed_line = composer._compose_line(task)
    expected_line = "    x 42 A complex task @tagged @important p:10 c:2025-08-01 s:2025-08-20 d:2025-08-27"
    assert composed_line == expected_line

###--- END: tests/test_composer.py ---###

---
### `src/composer.py`
###--- START: src/composer.py ---###

# src/composer.py
"""
Contains the Composer class for converting Task objects back into strings.
"""
import logging
from typing import List
from src.task import Task

logger = logging.getLogger(__name__)

class Composer:
    """
    Composes a list of Task objects back into a list of strings for file writing.
    """
    def compose_lines(self, tasks: List[Task]) -> List[str]:
        """
        Converts a list of Task objects into their string representations.

        Args:
            tasks (List[Task]): A list of sorted Task objects.

        Returns:
            List[str]: A list of strings ready to be written to the todo file.
        """
        lines = []
        for task in tasks:
            lines.append(self._compose_line(task))
        
        logger.info(f"Composed {len(lines)} lines.")
        return lines

    def _compose_line(self, task: Task) -> str:
        """
        Formats a single Task object into its string representation.
        
        The format is assembled in a specific order to maintain consistency.
        """
        parts = []

        # 1. Completion marker
        if task.is_completed:
            parts.append("x")
        
        # 2. Task number
        if task.number is not None:
            parts.append(str(task.number))
            
        # 3. Description
        parts.append(task.description)
        
        # 4. Tags
        if task.tags:
            formatted_tags = [f"@{tag}" for tag in task.tags]
            parts.append(" ".join(formatted_tags))
            
        # 5. Priority - ONLY if priority is greater than 0
        if task.priority > 0:
            parts.append(f"p:{task.priority}")
            
        # 6. Dates
        if task.creation_date:
            parts.append(f"c:{task.creation_date.strftime('%Y-%m-%d')}")
        if task.start_date:
            parts.append(f"s:{task.start_date.strftime('%Y-%m-%d')}")
        if task.due_date:
            parts.append(f"d:{task.due_date.strftime('%Y-%m-%d')}")

        # Join all parts with a space
        line = " ".join(parts)
        
        # Prepend indentation
        indent = "    " * task.indentation_level
        
        return f"{indent}{line}"

###--- END: src/composer.py ---###

---
### `tests/test_sorter.py`
###--- START: tests/test_sorter.py ---###

"""
Tests for the Sorter class in otm.sorter.
"""
from datetime import date
from otm.task import Task
from otm.sorter import Sorter

def test_task_sorting_logic():
    task_a = Task(raw_line="p1d2c2", description="p1d2c2", priority=1, due_date=date(2025, 8, 22), creation_date=date(2025, 8, 2))
    task_b = Task(raw_line="p2", description="p2", priority=2, creation_date=date(2025, 8, 3))
    tasks = [task_a, task_b]
    sorted_tasks = Sorter().sort_tasks(tasks)
    assert [t.description for t in sorted_tasks] == ["p2", "p1d2c2"]

###--- END: tests/test_sorter.py ---###

---
### `src/sorter.py`
###--- START: src/sorter.py ---###

# src/sorter.py
"""
Contains the Sorter class for ordering tasks.
"""
import logging
from typing import List
from datetime import date
from src.task import Task

logger = logging.getLogger(__name__)

class Sorter:
    """
    Sorts a list of Task objects based on a defined set of rules.
    """
    def sort_tasks(self, tasks: List[Task]) -> List[Task]:
        """
        Sorts tasks by priority (desc), due date (asc), and creation date (asc).
        """
        logger.info("Sorting tasks...")
        sorted_list = sorted(
            tasks,
            key=lambda t: (
                -t.priority,
                t.due_date or date.max,
                t.creation_date or date.max,
                t.number if t.number is not None else float('inf')
            )
        )
        logger.info("Tasks sorted successfully.")
        return sorted_list

###--- END: src/sorter.py ---###

---
### `tests/test_parser_attributes.py`
###--- START: tests/test_parser_attributes.py ---###

"""
Tests for the attribute parsing capabilities of the Parser class.
"""
from datetime import date
from otm.parser import Parser

def test_parser_handles_task_numbers():
    tasks = Parser().parse_lines(["123 this is a numbered task"])
    assert tasks[0].number == 123
    assert tasks[0].description == "this is a numbered task"

###--- END: tests/test_parser_attributes.py ---###

---
### `tests/test_parser.py`
###--- START: tests/test_parser.py ---###

"""
Tests for the Parser class in otm/parser.py.
"""
from otm.parser import Parser

def test_parser_handles_basic_tasks():
    raw_lines = ["this is a normal task", "x this is a completed task", "    this is an indented task"]
    parser = Parser()
    tasks = parser.parse_lines(raw_lines)
    assert len(tasks) == 3
    assert tasks[0].description == "this is a normal task"
    assert tasks[1].is_completed is True
    assert tasks[2].indentation_level == 1

###--- END: tests/test_parser.py ---###

---
### `src/parser.py`
###--- START: src/parser.py ---###

# src/parser.py
"""
Contains the Parser class for converting raw text lines into Task objects.
"""
import logging
import re
from typing import List, Optional, Dict
from datetime import datetime, date
from src.task import Task

logger = logging.getLogger(__name__)

class Parser:
    """
    Parses a list of raw strings from todo.txt into a list of Task objects.
    """
    def parse_lines(self, tasks_raw: List[str], ghosts_raw: List[str] = None) -> List[Task]:
        """
        Parses both regular tasks and ghost tasks from their raw lines.
        """
        if ghosts_raw is None:
            ghosts_raw = []
            
        tasks = self._parse_task_list(tasks_raw, is_ghost=False)
        ghosts = self._parse_task_list(ghosts_raw, is_ghost=True)
        
        all_tasks = tasks + ghosts
        
        logger.info(f"Parsed {len(tasks)} regular and {len(ghosts)} ghost tasks.")
        return all_tasks

    def _parse_task_list(self, raw_lines: List[str], is_ghost: bool) -> List[Task]:
        tasks = []
        parent_stack = []
        for line in raw_lines:
            if not line.strip() or line.strip().startswith('#'): continue
            
            task = self._parse_line(line, is_ghost=is_ghost)
            
            while parent_stack and task.indentation_level <= parent_stack[-1].indentation_level:
                parent_stack.pop()
            
            if parent_stack:
                parent = parent_stack[-1]
                parent.children.append(task)
                task.parent = parent
            
            parent_stack.append(task)
            tasks.append(task)
        return tasks

    def _parse_line(self, raw_line: str, is_ghost: bool = False) -> Task:
        """
        Parses a single line into a Task object.
        """
        line = raw_line
        leading_spaces = len(line) - len(line.lstrip(' '))
        indentation_level = leading_spaces // 4
        line = line.strip()

        is_constructor = False
        if line.startswith('$ '):
            is_constructor = True
            line = line[2:].strip()

        is_completed = False
        if line.startswith('x '):
            is_completed = True
            line = line[2:].strip()

        number: Optional[int] = None
        num_match = re.match(r'^(\d+)\s', line)
        if num_match:
            number = int(num_match.group(1))
            line = line[num_match.end():].strip()

        def extract_date(pattern: str, text: str):
            match = re.search(pattern, text)
            if not match: return None, text
            try:
                dt = datetime.strptime(match.group(1), '%Y-%m-%d').date()
                text = text.replace(match.group(0), '')
                return dt, text
            except ValueError:
                logger.warning(f"Invalid date format found: '{raw_line}'")
                return None, text

        creation_date, line = extract_date(r'\sc:(\d{4}-\d{2}-\d{2})', line)
        due_date, line = extract_date(r'\sd:(\d{4}-\d{2}-\d{2})', line)
        start_date, line = extract_date(r'\ss:(\d{4}-\d{2}-\d{2})', line)
        next_recurrence_date, line = extract_date(r'\srd:(\d{4}-\d{2}-\d{2})', line)

        if creation_date is None and not is_ghost:
            creation_date = date.today()

        recurrence = None
        recurrence_match = re.search(r'\sr:(\S+)', line)
        if recurrence_match:
            rule_str = recurrence_match.group(1)
            line = line.replace(recurrence_match.group(0), '')
            try:
                recurrence = dict(item.split("=") for item in rule_str.split(";"))
            except ValueError:
                recurrence = {"rule": rule_str} # Handle simple rules like r:daily
                
        tags = re.findall(r'@(\S+)', line)
        line = re.sub(r'\s*@\S+', '', line).strip()

        priority = 0
        priority_match = re.search(r'\sp:(\d+)', line)
        if priority_match:
            priority = int(priority_match.group(1))
            line = line.replace(priority_match.group(0), '')
        else:
            priority_bangs = re.search(r'(\s!+)$', line)
            if priority_bangs:
                priority = len(priority_bangs.group(1).replace(" ", ""))
                line = line[:priority_bangs.start()]
        
        description = line.strip()

        return Task(
            raw_line=raw_line, description=description,
            is_completed=is_completed, indentation_level=indentation_level,
            number=number, creation_date=creation_date,
            due_date=due_date, start_date=start_date,
            is_ghost=is_ghost, recurrence=recurrence,
            next_recurrence_date=next_recurrence_date,
            tags=tags, priority=priority,
            is_constructor=is_constructor
        )

###--- END: src/parser.py ---###

---
### `src/file_manager.py`
###--- START: src/file_manager.py ---###

# src/file_manager.py
"""
Handles safe reading and writing of files.
"""
import os
import logging
from typing import List

logger = logging.getLogger(__name__)

class FileManager:
    """
    Manages atomic file writing to prevent data corruption.
    """
    @staticmethod
    def atomic_write(filepath: str, lines: List[str]):
        """
        Atomically writes a list of lines to a file.

        It writes to a temporary file first, then renames it to the
        final destination to ensure the operation is atomic.

        Args:
            filepath (str): The final path of the file to write.
            lines (List[str]): The lines of content to write to the file.
        """
        temp_filepath = f"{filepath}.tmp"
        try:
            with open(temp_filepath, 'w', encoding='utf-8') as f:
                for line in lines:
                    f.write(f"{line}\n")
            
            os.rename(temp_filepath, filepath)
            logger.info(f"Successfully wrote to {filepath}")
        except IOError as e:
            logger.error(f"Failed to write to file {filepath}: {e}")
            # Clean up the temp file if it exists
            if os.path.exists(temp_filepath):
                os.remove(temp_filepath)
        except Exception as e:
            logger.error(f"An unexpected error occurred during file write: {e}")
            if os.path.exists(temp_filepath):
                os.remove(temp_filepath)

###--- END: src/file_manager.py ---###

---
### `tests/test_task.py`
###--- START: tests/test_task.py ---###

"""
Tests for the Task class in otm.task.
"""
from otm.task import Task

def test_task_instantiation():
    task = Task(raw_line="this is a basic task", description="this is a basic task")
    assert task.raw_line == "this is a basic task"
    assert task.is_completed is False
    assert task.priority == 0

###--- END: tests/test_task.py ---###

---
### `src/task.py`
###--- START: src/task.py ---###

# src/task.py
"""
Defines the Task class, which represents a single to-do item.
"""
from dataclasses import dataclass, field
from datetime import date
from typing import Optional, List, Dict

@dataclass
class Task:
    raw_line: str
    description: str
    number: Optional[int] = None
    is_completed: bool = False
    priority: int = 0
    creation_date: Optional[date] = None
    due_date: Optional[date] = None
    start_date: Optional[date] = None
    tags: List[str] = field(default_factory=list)
    virtual_tags: List[str] = field(default_factory=list)
    
    is_ghost: bool = False
    recurrence: Optional[Dict[str, str]] = None
    next_recurrence_date: Optional[date] = None

    indentation_level: int = 0
    parent: Optional['Task'] = None
    children: List['Task'] = field(default_factory=list)

    # --- NEW: Flag to identify a constructor task ---
    is_constructor: bool = False

    def __repr__(self):
        num = f"#{self.number}" if self.number else ""
        status = "[x]" if self.is_completed else "[ ]"
        prefix = "GHOST " if self.is_ghost else ""
        constructor_prefix = "CONSTRUCTOR " if self.is_constructor else ""
        return f"<Task {constructor_prefix}{prefix}{status}{num} '{self.description[:30]}...'>"

###--- END: src/task.py ---###

---
### `tests/test_lock.py`
###--- START: tests/test_lock.py ---###

"""
Tests for the file locking mechanism in otm/lock.py.
"""
import os
from otm.lock import acquire_lock, release_lock, LOCK_FILE

def test_lock_acquire_and_release(tmp_path):
    os.chdir(tmp_path)
    assert acquire_lock() is True
    assert os.path.exists(LOCK_FILE)
    assert acquire_lock() is False
    release_lock()
    assert not os.path.exists(LOCK_FILE)
    assert acquire_lock() is True
    release_lock()

###--- END: tests/test_lock.py ---###

---
### `tests/test_config.py`
###--- START: tests/test_config.py ---###

"""
Tests for the Config class in otm/config.py.
"""
import pytest
from otm.config import Config

def test_config_loads_successfully(tmp_path):
    todo_content = "###---todo---###\na task\n###---todo end---###"
    p = tmp_path / "todo.txt"
    p.write_text(todo_content)
    config = Config(filepath=p)
    assert config.filepath == p
    assert config.tasks_raw == ["a task"]

def test_config_raises_error_if_file_not_found():
    with pytest.raises(FileNotFoundError):
        Config(filepath="non_existent_file.txt")

###--- END: tests/test_config.py ---###

---
### `src/lock.py`
###--- START: src/lock.py ---###

"""
Handles file-based locking to prevent concurrent script execution.
"""
import os
import logging

logger = logging.getLogger(__name__)
LOCK_FILE = ".todo.lock"

def acquire_lock():
    """
    Acquires a lock by creating a .todo.lock file.

    Returns:
        bool: True if the lock was acquired, False otherwise.
    """
    if os.path.exists(LOCK_FILE):
        logger.error("Lock file already exists. Another instance may be running.")
        return False
    try:
        with open(LOCK_FILE, 'w', encoding='utf-8') as f:
            f.write(str(os.getpid()))
        logger.info(f"Lock acquired. PID: {os.getpid()}")
        return True
    except IOError as e:
        logger.error(f"Failed to acquire lock: {e}")
        return False

def release_lock():
    """
    Releases the lock by deleting the .todo.lock file.
    """
    if os.path.exists(LOCK_FILE):
        try:
            os.remove(LOCK_FILE)
            logger.info("Lock released.")
        except IOError as e:
            logger.error(f"Failed to release lock: {e}")

###--- END: src/lock.py ---###

---
### `pyproject.toml`
###--- START: pyproject.toml ---###

[build-system]
requires = ["setuptools>=61.0"]
build-backend = "setuptools.build_meta"

[project]
name = "brydo"
version = "0.2.0"
description = "A feature-rich, text-file-based task manager."
dependencies = [
    "PyYAML==6.0.1",
    "click==8.1.7",
    "rich==13.7.1",
    "python-dateutil"
]

[project.scripts]
bd = "otm.cli:cli"

[project.optional-dependencies]
dev = [
    "pytest==8.4.0",
    "pytest-mock==3.14.0",
]

[tool.setuptools.packages.find]
where = ["src"]

###--- END: pyproject.toml ---###
---

### `todo.log`
###--- START: todo.log ---###

2025-08-20 20:58:50 - root - INFO - Logging has been setup.
2025-08-20 20:58:50 - __main__ - INFO - Application starting...
2025-08-20 20:58:50 - src.config - INFO - Loading and parsing configuration from: todo.txt
2025-08-20 20:58:50 - src.config - WARNING - Section 'constructers' not found in the file.
2025-08-20 20:58:50 - src.config - ERROR - Error parsing YAML content in todo.txt: while scanning for the next token
found character '@' that cannot start any token
  in "<unicode string>", line 2, column 1:
    @tags
    ^
2025-08-20 20:58:50 - __main__ - INFO - Configuration loaded successfully.
2025-08-20 20:58:50 - __main__ - INFO - Application finished.
2025-08-20 22:52:13 - root - INFO - Logging has been setup.

###--- END: todo.log ---###

---
### `src/logger.py`
###--- START: src/logger.py ---###

# src/logger.py
"""
Configures the centralized logging system for the application.
"""
import logging
import sys

def setup_logging():
    """
    Sets up logging to both a file (todo.log) and the console.
    """
    # Create a logger object
    logger = logging.getLogger()
    logger.setLevel(logging.INFO) # Set the lowest level of logging to capture

    # Create a formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # File handler - logs to todo.log
    file_handler = logging.FileHandler('todo.log')
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    # Console handler - logs to stdout
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # Add handlers to the logger
    # Check if handlers have already been added to avoid duplication
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    logging.info("Logging has been setup.")

###--- END: src/logger.py ---###

---
### `src/config.py`
###--- START: src/config.py ---###

# src/config.py
"""
Handles the loading and parsing of the todo.txt file, including all configuration sections.
"""
import logging
import os
import re
import yaml

logger = logging.getLogger(__name__)

class Config:
    """
    Manages the application configuration by parsing the todo.txt file.
    """
    def __init__(self, filepath='todo.txt'):
        self.filepath = filepath
        self.tasks_raw = []
        self.ghosts_raw = []
        self.tags_config = {}
        self.aliases_config = {}
        self.constructors_config = {}
        self.defaults_config = {}

        if not os.path.exists(self.filepath):
            logger.error(f"Configuration file not found at: {self.filepath}")
            raise FileNotFoundError(f"todo.txt not found: {self.filepath}")
        self._load_and_parse_file()

    def _load_and_parse_file(self):
        logger.info(f"Loading and parsing configuration from: {self.filepath}")
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            self.tasks_raw = self._extract_section(content, 'todo')
            self.ghosts_raw = self._extract_section(content, 'ghosts')
            
            tags_content = self._extract_section(content, 'tags', is_yaml=True)
            aliases_content = self._extract_section(content, 'alias', is_yaml=True)
            constructors_content = self._extract_section(content, 'constructers', is_yaml=True)
            defaults_content = self._extract_section(content, 'default values', is_yaml=True)

            if tags_content: self.tags_config = yaml.safe_load('\n'.join(tags_content)) or {}
            if aliases_content: self.aliases_config = yaml.safe_load('\n'.join(aliases_content)) or {}
            if constructors_content: self.constructors_config = yaml.safe_load('\n'.join(constructors_content)) or {}
            if defaults_content: self.defaults_config = yaml.safe_load('\n'.join(defaults_content)) or {}
            
            logger.info("Successfully parsed all configuration sections.")

        except yaml.YAMLError as e:
            logger.error(f"Error parsing YAML content in {self.filepath}: {e}")
        except Exception as e:
            logger.error(f"An unexpected error occurred while reading {self.filepath}: {e}", exc_info=True)

    def _extract_section(self, content, section_name, is_yaml=False):
        pattern = re.compile(
            rf"###---{re.escape(section_name)}---###\n(.*?)\n###---{re.escape(section_name)} end---###", re.DOTALL
        )
        match = pattern.search(content)
        if not match:
            # For ghosts, it's okay if the section doesn't exist.
            if section_name != 'ghosts':
                logger.warning(f"Section '{section_name}' not found in the file.")
            return []
        section_content = match.group(1).strip().split('\n')
        if is_yaml:
            return [line for line in section_content if not line.strip().startswith('#')]
        return section_content

###--- END: src/config.py ---###
---
### `requirements.txt`
###--- START: requirements.txt ---###

# requirements.txt
PyYAML==6.0.1
pytest==8.4.0
pytest-mock==3.14.0
click==8.1.7
rich==13.7.1

###--- END: requirements.txt ---###
---
### `otm.py`
###--- START: otm.py ---###

#!/usr/bin/env python3
"""
Brydo Task Manager (otm)

A feature-rich, text-file-based task manager.
"""
import click
import os
from src.core import process_tasks, get_tasks, add_task, complete_task
from src.display import display_tasks
from src.logger import setup_logging

# Set up logging at the very start
setup_logging()

BOILERPLATE_CONTENT = """###---todo---###
1 Welcome to brydo!
    This is a sub-task. Complete it to complete the parent task.
x A completed task @done
###---todo end---###
###---ghosts---###
A daily recurring task r:freq=daily
###---ghosts end---###
###---tags---###
# Add tag colors here in YAML format
###---tags end---###
###---alias---###
# Add aliases here in YAML format
###---alias end---###
"""

@click.group()
def cli():
    """Brydo Task Manager."""
    pass

@cli.command()
@click.option('--file', '-f', 'filepath', default='todo.txt', help='Path to the todo.txt file.')
@click.option('--backup', is_flag=True, help='Create a .bak backup before processing.')
def process(filepath, backup):
    """
    Process the todo.txt file (sort, add dates, etc.).
    """
    click.echo(f"Processing {filepath}...")
    process_tasks(todo_filepath=filepath, backup=backup)
    click.echo("✅ Done.")

@cli.command()
@click.option('--file', '-f', 'filepath', default='todo.txt', help='Path to the todo.txt file.')
@click.option('--tag', '-t', help='Filter tasks by a specific tag.')
def list(filepath, tag):
    """
    List and filter tasks without modifying the file.
    """
    tasks = get_tasks(todo_filepath=filepath, tag_filter=tag)
    display_tasks(tasks)

@cli.command()
@click.argument('description')
@click.option('--file', '-f', 'filepath', default='todo.txt', help='Path to the todo.txt file.')
def add(description, filepath):
    """
    Add a new task.
    """
    add_task(filepath, description)
    click.echo(f"Added task: '{description}'")

@cli.command()
@click.argument('task_number', type=int)
@click.option('--file', '-f', 'filepath', default='todo.txt', help='Path to the todo.txt file.')
def done(task_number, filepath):
    """
    Mark a task as done.
    """
    complete_task(filepath, task_number)
    click.echo(f"Marked task #{task_number} as done.")

@cli.command()
@click.option('--file', '-f', 'filepath', default='todo.txt', help='Path to the todo.txt file.')
def init(filepath):
    """
    Creates a new todo.txt file with boilerplate if it doesn't exist.
    """
    if os.path.exists(filepath):
        click.echo(f"'{filepath}' already exists. No action taken.")
    else:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(BOILERPLATE_CONTENT)
        click.echo(f"✅ Created a new file at '{filepath}'.")


if __name__ == '__main__':
    cli()

###--- END: otm.py ---###
---
### `todo.txt`
###--- START: todo.txt ---###

###---todo.txt---###

# philosophy:
#   this is not a calendar. it is a todolist. for specific times and scheduling behaviour look to a calendar
#

# this is the basis upon which the main script iterates and performs all its actions

# the script will look for the below fences to deliniate specific areas of the todo list.
###---todo---###
this is a task #<--each new line is a new task
this is a task too #<--you see this is a new line and so it is a new task
x this is a completed task and I will be moved #<-- lines starting with x (and space) are completed
# completed tasks are moved to the done.txt upon script scanning
1 this task has been identified and numbered and now have a status of pending#<-- the script has picked this up on a run through and assigned it a task number of 1
# tasks have a status property. some properties are inferred like the pending property above. @@pending is the explicit virtual tag for this tatus.
tasks without numbers haven't been processed yet but are stil tasks
tasks can have @tags #<-- this task is tagged with the tags tagged
you can use @tags in the middle of @task and they will be processed #<-- this tag has been processed below and would be replaced by the below line
2 you can use tags in the middle of a task and they wil be processed @tags @task #<-- if the above line was processed it would change into this line (@ symbols removed and tags appended to the end)
if @tags are on the end of a task they are @removed #<-- this tag has been processed below and would be replaced by the below line
3 if tags are on the end of a task they are @tags @removed #<-- tags that are the last word of a task are removed from the task and appended to the end of the task
# Projects are tasks with nested tags. when they are picked up by the script they have an appropriate numbering convention as seen below. subtasks block their parent project and their parent project is blocked but its subtasks.
#   their blocked or blocking state is stored as the appropriate blocked or blocking status.
4 this is a project and I depend on my subtasks and I have a status of blocked #<-- blocked by 4.1, 4.2 and 4.3 explicit virtual tag is @@blocked
    4.1 tasks with nested tasks are always projects #<-- has a status of blocking and is blocking 4.1
    4.2 this task and the task above are called subtasks #<-- has a status of blocking and is blocking 4.1 explicit virtual tag is @@blocking
    4.3 I am also dependant on my subtasks I have a status of bocked #<-- blocked by 4.3.1, 4.3.2 and 4.3.3
        4.3.1 the above task is also considdered a project
        4.3.2 this task and the task above are subtasks of
        4.3.3 complete all of us 3 4.3.3 4.3.2 4.3.1 before completing our parent project
x 5 here is another completed task considder me moved to done I have made room number 5
5 task numbers are recycled as they become available #<-- note how this new task has been given the number of 5 as it is now available since the previous task with 5 has been completed
6 projects are identified are automatically identified by the script when they see the indentation
    6.1 I have caused the script to recognise that 6 is a project
w 7 the user has placed a w at the start indicating they are waiting on something else to happen before this can be completed  #<-- this task will be changed into the task below upon script scan
7 the user has placed a w at the start indicating they are waiting on something else to happen before this can be completed @@waiting #<--this `@@` is a virtual tag, the script has removed the w and appended the @@waiting status tag
# some virtual tags are mutually exclusive. i will list them now and tell you how they interact. @@no means not doing and overrides all other virtual status. @@blocked similarly overides. @@notyet sits below blocked and @@blocking, @@waiting and @@pending sit in the same group and can be used together.
this is an unprocessed task that that the user has explicitly stated its virtual tags @@no @@waiting #<-- note that this task when processed will have both statuses but only the @@no will be active. if @@no is removed @@waiting will be invoked.
8 tasks can have any number of priority levels and I have a priority of none
9 I have a priority of 1 ! #<--- the `!` symbol delineates priority
10 I have a priority of 2 !!
11 I have a 3 !!! priority #<-- priorities don't have to be at the end
11 I have no priority! #<-- there was no space before the `!` and so no priority was given
12 I have a priority of 4 !!!!
I have a priority of 27 !!!!!!!!!!!!!!!!!!!!!!!!!!!
I also have a priority of 27 p:27 <--priorities can also take this form
n 13 this is a task i have decided not to do #<-- this line will be replaced with the line below on scan
13 this is a task i have decided not to do @@no #<-- the scan has assigned the @@no virtual tag
# there is a sorting function that asks if i want to archive or delete @@no tasks, and if i say they are to be archived or deleted they will be either be completed deteted or moved to the archive.txt and their numbers become available
I am a task and i have a due date thats upcomming d:2025-08-27 #<--the script is intillegent enought to know that the letter I is allowed to be used with a space next to it at the start of a task line
14 I am a task and i have a due date upcomming d:2025-08-27 @@upcoming <--scanned by the script and because the date was before the due date it was assigned a virtual tag of @@upcoming
I am a task and i have a due date thats due d:2025-08-27
15 I am a task and i have a due date thats due d:2025-08-20 @@due #<--scanned by the script and because the due date is today it is assigned @@due
I am a task and i have a due date thats overdue d:2025-07-21
16 I am a task and i have a due date thats overdue d:2025-07-21 @@overdue <--scanned by the script and because the due date is not today and is in the past it is assigned @@overdue
I will recur every 7 days d:2025-08-20 r:freq=weekly;by=thursday #<--supports a wide range of recurrance types including but not limited too weekdays,fortnightly, monthly,every monday, every tuesday etc.
g17 I will recur every 7 days d:2025-08-20 r:freq=weekly;by=thursday #<--note g17 delineates a ghost task. this is an internal task spawning tasks on the appropriate date. more on this in the comment below.
# a ghost task owns the number it is assinged. no other task can use this number except tasks it spawns. a ghost task checks at run time if the due date is today and if it is it will spawn a new task with the same name for completing. the new task will have the task number of the ghost task, in this occasion it is 17. if there is an existing task with 17 (which is a spawned task) it will be overidden by the new one
$ name:daily this is is a property constructer r:freq=daily @cool-functionality #<-- lines starting with $ create a set of rules for all nested tasks to inherit
    this task will get daily recurrenc and cool-functionaliy tag
    this task will also get those tags <--this and the task above will inherit the properties of the constructor including the text string.
18 this is is a property constructer this task will get daily recurrenc and cool-functionaliy tag r:freq=daily @cool-functionality
19 this is is a property constructer this task will also get those tags r:freq=daily @cool-functionality #<-- this and the task above have inherited the properties of the `daily` constructor as well as being prepended by the task string.
$ daily #<-- once constructors have been defined they can be called by name
    this task will also inherit the daily properties
20 this is is a property constructer this task will also inherit the daily properties r:freq=daily @cool-funtionality
27 tasks will often not be in numerical order #<-- jumped from 20 to 27
22 as sometimes tasks are finished and so they leave numerical gaps
21 projects can recur too r:freq=fortnightly;by=thursday
    21.1 this subtask will respawn with parent project from the ghost task with the same frequency
this task is using a recurrence alisa r:fortnightly
23 tasks can have start dates s:2025-10-10 #<-- handy to not list if you cannot start and get the @@notyet attribute
p 24 this task has been postponed until later d:2025-08-25 #<-- user has inputted a p to postpone this task by a defined amount
24 this task has been postponed until later d:2025-09-09 #<-- 15 days was added to this date as the defualt value from the defaults set the the default values section
p:1w 25 this task has been postponed 1 week d:2025-08-25 #<-- user can specify the postpone period
###---todo end---###
# the tags section is in yaml
#   this section will let you specify colours for each tag that will be displayed in terminal if the sscript prints them to terminal.
###---tags---###
tags:
@tags
- colour:red
@task
- coulor:blue
@removed
- colour:black
virtual-tags:
@@upcomming
- colour:green
@@no
    - colour:bright-red
@@waiting
- colour:orange
@@due
- colour:green
@@overdue
- colour:red
@@blocked
- colour:grey
# tags can inherit other tags.
tag-inheritence:
# if this list is filtered by @computer it will automatically list @python, @terminal, @email
# if i use computer as a tag however it will not automatially assign the other tags.
@computer
- @python
- @terminal
- @email
@home
- @yard
- @kitchen
- @house
###---tags end---###
###---alias---###
# this is the alia section where you can setup your own alias for different things
aliases:
# overrides
- fortnightly:"freq=weekly;interval=2"   # user overrides built-in
- thursday:"freq=weekly;by=thursday"     # explicit user rule

# new custom aliases
- 1st-monday:"freq=monthly;by=1st-monday"
- last-friday:"freq=monthly;by=last-friday"
- payday:"freq=monthly;by=last-friday"
###---alias end---###
###---constructers---###
# constructers that have been parsed are removed from their todo location and stored here for future use
daily
- str:"this is is a property constructer"
- freq:daily
- tags:@cool-functionality
###---contsructers end---###
###---default values---###
- postpone:15d
###---default values end---###
###---todo.txt end---###

###--- END: todo.txt ---###
---
###--- END: CODE ---###
