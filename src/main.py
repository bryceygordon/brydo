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
