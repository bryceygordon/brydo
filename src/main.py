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
from src.sorter import Sorter
from src.composer import Composer
from src.file_manager import FileManager

def main(todo_filepath='todo.txt'):
    """
    Main function to run the application.

    Args:
        todo_filepath (str): The path to the todo.txt file.
                             Defaults to 'todo.txt' in the current directory.
    """
    # Set up logging first
    setup_logging()
    logger = logging.getLogger(__name__)

    # Ensure the lock file is in the same directory as the script to avoid conflicts
    # when running against different todo.txt files.
    if not acquire_lock():
        sys.exit(1)

    try:
        logger.info(f"Application starting for {todo_filepath}...")
        
        # 1. Load configuration and raw task lines
        config = Config(filepath=todo_filepath)
        
        # 2. Parse raw lines into Task objects
        parser = Parser()
        tasks = parser.parse_lines(config.tasks_raw)

        # 3. Sort the Task objects
        sorter = Sorter()
        sorted_tasks = sorter.sort_tasks(tasks)
        
        # 4. Compose Task objects back into strings
        composer = Composer()
        composed_lines = composer.compose_lines(sorted_tasks)
        
        # 5. Write the composed lines back to the file
        FileManager.atomic_write(todo_filepath, composed_lines)

        logger.info("Processing complete. File has been updated.")

    except FileNotFoundError as e:
        logger.error(f"Critical error: {e}")
        # Ensure lock is released even on file not found
        release_lock()
        sys.exit(1)
    except Exception as e:
        logger.error(f"An unexpected critical error occurred: {e}", exc_info=True)
        # Ensure lock is released on any other exception
        release_lock()
        sys.exit(1)
    finally:
        # This will run if the try block completes successfully
        release_lock()


if __name__ == "__main__":
    main()
