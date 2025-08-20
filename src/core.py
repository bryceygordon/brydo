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
from src.processor import NumberingProcessor, ProjectProcessor, StatusProcessor
from src.sorter import Sorter
from src.composer import Composer
from src.file_manager import FileManager
from src.task import Task

logger = logging.getLogger(__name__)

def get_tasks(todo_filepath: str, tag_filter: Optional[str] = None) -> List[Task]:
    """
    Reads, parses, processes, and filters tasks without writing changes.
    """
    logger.info(f"Getting tasks from {todo_filepath}...")
    
    config = Config(filepath=todo_filepath)
    parser = Parser()
    tasks = parser.parse_lines(config.tasks_raw)

    # Apply all processors in order
    numbering_processor = NumberingProcessor()
    numbering_processor.process(tasks)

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
    """
    Marks a task as complete by getting all tasks, modifying the target, and rewriting.
    """
    logger.info(f"Attempting to mark task #{task_number} as complete.")
    
    tasks = get_tasks(todo_filepath)

    task_to_complete = next((task for task in tasks if task.number == task_number), None)
    
    if not task_to_complete:
        logger.error(f"Task with number {task_number} not found.")
        return

    task_to_complete.is_completed = True
    
    # Re-sort and write the updated tasks back
    sorter = Sorter()
    sorted_tasks = sorter.sort_tasks(tasks)
    composer = Composer()
    composed_lines = composer.compose_lines(sorted_tasks)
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
