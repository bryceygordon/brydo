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
from src.processor import ProjectProcessor, StatusProcessor
from src.sorter import Sorter
from src.composer import Composer
from src.file_manager import FileManager
from src.task import Task

logger = logging.getLogger(__name__)

def get_tasks(todo_filepath: str, tag_filter: Optional[str] = None) -> List[Task]:
    """
    Reads, parses, processes, and filters tasks without writing changes.
    """
    # ... (this function remains the same)
    logger.info(f"Getting tasks from {todo_filepath}...")
    
    config = Config(filepath=todo_filepath)
    parser = Parser()
    tasks = parser.parse_lines(config.tasks_raw)

    project_processor = ProjectProcessor()
    project_processor.process(tasks)
    
    status_processor = StatusProcessor()
    status_processor.process(tasks)

    if tag_filter:
        tasks = [task for task in tasks if tag_filter in task.tags]
        logger.info(f"Filtered tasks by tag: @{tag_filter}")

    sorter = Sorter()
    sorted_tasks = sorter.sort_tasks(tasks)
    
    return sorted_tasks

def add_task(todo_filepath: str, description: str):
    """
    Adds a new task to the todo.txt file.
    """
    logger.info(f"Adding new task: '{description}'")
    try:
        with open(todo_filepath, "r+", encoding="utf-8") as f:
            lines = f.readlines()
            # Find the end of the todo section
            try:
                end_index = lines.index("###---todo end---###\n")
                lines.insert(end_index, f"{description}\n")
            except ValueError:
                logger.error("Could not find '###---todo end---###' fence in the file.")
                return

            f.seek(0)
            f.writelines(lines)
            logger.info("Task added successfully.")
    except FileNotFoundError:
        logger.error(f"File not found: {todo_filepath}")

def complete_task(todo_filepath: str, task_number: int):
    """
    Marks a task as complete.
    """
    logger.info(f"Marking task #{task_number} as complete.")
    
    # We must run the full process first to ensure numbers are assigned
    process_tasks(todo_filepath)
    
    parser = Parser()
    config = Config(filepath=todo_filepath)
    tasks = parser.parse_lines(config.tasks_raw)

    task_found = False
    for task in tasks:
        if task.number == task_number:
            if not task.is_completed:
                # Prepend 'x ' to the original raw line
                task.raw_line = f"x {task.raw_line}"
                task.is_completed = True
            task_found = True
            break
    
    if not task_found:
        logger.error(f"Task with number {task_number} not found.")
        return

    # Compose and write the updated tasks back
    composer = Composer()
    composed_lines = composer.compose_lines(tasks)
    FileManager.atomic_write(todo_filepath, composed_lines)
    logger.info(f"Task {task_number} marked as complete.")


def process_tasks(todo_filepath='todo.txt'):
    """
    The main processing pipeline for the application.
    """
    if not acquire_lock():
        sys.exit(1)

    try:
        logger.info(f"Core processing started for {todo_filepath}...")
        
        # This function has been simplified to call get_tasks to get the
        # fully processed list, which is then composed.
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
