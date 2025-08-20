# src/core.py
"""
Core processing logic for the Brydo Task Manager.
"""
import logging
import sys
from typing import List, Optional
from src.config import Config
from src.lock import acquire_lock, release_lock
from src.parser import Parser
from src.processor import RecurrenceProcessor, NumberingProcessor, ProjectProcessor, StatusProcessor
from src.sorter import Sorter
from src.composer import Composer
from src.file_manager import FileManager
from src.task import Task

logger = logging.getLogger(__name__)

def get_tasks(todo_filepath: str, tag_filter: Optional[str] = None) -> List[Task]:
    """
    Reads, parses, processes, and filters tasks.
    """
    logger.info(f"Getting tasks from {todo_filepath}...")
    
    config = Config(filepath=todo_filepath)
    parser = Parser()
    # CORRECTED CALL: Pass both task lists to the parser
    tasks = parser.parse_lines(config.tasks_raw, config.ghosts_raw)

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
    sorted_tasks = sorter.sort_tasks(all_tasks)
    
    return sorted_tasks
# ... (rest of the file remains the same)
def add_task(todo_filepath: str, description: str):
    logger.info(f"Adding new task: '{description}'")
    try:
        with open(todo_filepath, "r+", encoding="utf-8") as f:
            lines = f.readlines()
            try:
                end_index = lines.index("###---todo end---###\n")
                lines.insert(end_index, f"{description}\n")
            except ValueError:
                logger.error("Could not find '###---todo end---###' fence.")
                return
            f.seek(0)
            f.writelines(lines)
            logger.info("Task added successfully.")
    except FileNotFoundError:
        logger.error(f"File not found: {todo_filepath}")

def complete_task(todo_filepath: str, task_number: int):
    logger.info(f"Attempting to mark task #{task_number} as complete.")
    tasks = get_tasks(todo_filepath)
    task_to_complete = next((task for task in tasks if task.number == task_number), None)
    if not task_to_complete:
        logger.error(f"Task with number {task_number} not found.")
        return
    task_to_complete.is_completed = True
    sorter = Sorter()
    sorted_tasks = sorter.sort_tasks(tasks)
    composer = Composer()
    composed_lines = composer.compose_lines(sorted_tasks)
    FileManager.atomic_write(todo_filepath, composed_lines)
    logger.info(f"Task {task_number} marked as complete.")

def process_tasks(todo_filepath='todo.txt'):
    if not acquire_lock():
        sys.exit(1)
    try:
        logger.info(f"Core processing started for {todo_filepath}...")
        tasks_to_process = get_tasks(todo_filepath)
        composer = Composer()
        composed_lines = composer.compose_lines(tasks_to_process)
        FileManager.atomic_write(todo_filepath, composed_lines)
        logger.info("Core processing complete. File has been updated.")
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
