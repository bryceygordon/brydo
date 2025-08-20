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
        config = Config(filepath='todo.txt')
        logger.info("Configuration loaded successfully.")
        
        parser = Parser()
        tasks = parser.parse_lines(config.tasks_raw)
        logger.info(f"Successfully parsed {len(tasks)} tasks.")

        sorter = Sorter()
        sorted_tasks = sorter.sort_tasks(tasks)
        logger.info(f"Successfully sorted {len(sorted_tasks)} tasks.")
        
        logger.info("Application finished.")

    except FileNotFoundError as e:
        logger.error(f"Critical error: {e}")
    except Exception as e:
        logger.error(f"An unexpected critical error occurred: {e}", exc_info=True)
    finally:
        release_lock()

if __name__ == "__main__":
    main()
