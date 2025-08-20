#!/usr/bin/env python3
"""
Brydo Task Manager (otm)

Main entry point for the command-line interface.
"""
import logging
import sys
from src.logger import setup_logging
from src.config import Config
from src.lock import acquire_lock, release_lock
from src.parser import Parser
from src.sorter import Sorter
from src.composer import Composer
from src.file_manager import FileManager

def main():
    """
    Main function to run the application.
    """
    setup_logging()
    logger = logging.getLogger(__name__)

    if not acquire_lock():
        sys.exit(1)

    try:
        logger.info("Application starting...")
        
        # 1. Load configuration and raw task lines
        config = Config(filepath='todo.txt')
        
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
        # This is commented out for now to avoid modifying the file
        # until we are sure all logic is complete.
        # FileManager.atomic_write('todo.txt', composed_lines)

        logger.info("Processing complete. File write is currently disabled.")
        logger.info("Application finished.")

    except FileNotFoundError as e:
        logger.error(f"Critical error: {e}")
    except Exception as e:
        logger.error(f"An unexpected critical error occurred: {e}", exc_info=True)
    finally:
        release_lock()


if __name__ == "__main__":
    main()
