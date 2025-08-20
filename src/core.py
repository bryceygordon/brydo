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
