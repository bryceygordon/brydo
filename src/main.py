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
from src.processor import ProjectProcessor # Import the new processor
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
        
        # 1. Load config and raw lines
        config = Config(filepath=todo_filepath)
        
        # 2. Parse raw lines into a list of structured Task objects
        parser = Parser()
        tasks = parser.parse_lines(config.tasks_raw)

        # 3. Apply processing logic (NEW STEP)
        project_processor = ProjectProcessor()
        project_processor.process(tasks) # This modifies tasks in-place

        # 4. Sort the processed tasks
        sorter = Sorter()
        sorted_tasks = sorter.sort_tasks(tasks)
        
        # 5. Compose tasks back into strings
        composer = Composer()
        # NOTE: We need to compose from a flat list of top-level tasks.
        # The parser returns all tasks, but for writing we only want the root tasks.
        # This will be refined later, for now we compose all tasks.
        composed_lines = composer.compose_lines(sorted_tasks)
        
        # 6. Write back to the file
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
