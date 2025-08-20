# src/core.py
"""
Core processing logic for the Brydo Task Manager.
"""
import logging
import sys
from src.config import Config
from src.lock import acquire_lock, release_lock
from src.parser import Parser
from src.processor import ProjectProcessor, StatusProcessor
from src.sorter import Sorter
from src.composer import Composer
from src.file_manager import FileManager

logger = logging.getLogger(__name__)

def process_tasks(todo_filepath='todo.txt'):
    """
    The main processing pipeline for the application.
    """
    if not acquire_lock():
        sys.exit(1)

    try:
        logger.info(f"Core processing started for {todo_filepath}...")
        
        config = Config(filepath=todo_filepath)
        parser = Parser()
        tasks = parser.parse_lines(config.tasks_raw)

        project_processor = ProjectProcessor()
        project_processor.process(tasks)
        
        status_processor = StatusProcessor()
        status_processor.process(tasks)

        sorter = Sorter()
        sorted_tasks = sorter.sort_tasks(tasks)
        
        composer = Composer()
        composed_lines = composer.compose_lines(sorted_tasks)
        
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
