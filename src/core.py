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

    Args:
        todo_filepath (str): The path to the todo.txt file.
        tag_filter (Optional[str]): A tag to filter the tasks by.

    Returns:
        List[Task]: A list of sorted and filtered Task objects.
    """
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


def process_tasks(todo_filepath='todo.txt'):
    """
    The main processing pipeline for the application.
    """
    if not acquire_lock():
        sys.exit(1)

    try:
        logger.info(f"Core processing started for {todo_filepath}...")
        
        # This function reuses the get_tasks logic to avoid code duplication
        # In a real run, we don't need the returned tasks, just the processing.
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
