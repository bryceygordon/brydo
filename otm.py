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

def main():
    """
    Main function to run the application.
    """
    setup_logging()
    logger = logging.getLogger(__name__)

    if not acquire_lock():
        sys.exit(1) # Exit if lock is not acquired

    try:
        logger.info("Application starting...")
        config = Config(filepath='todo.txt')
        logger.info("Configuration loaded successfully.")
        
        parser = Parser()
        tasks = parser.parse_lines(config.tasks_raw)

        # For now, we just print the number of parsed tasks
        logger.info(f"Successfully parsed {len(tasks)} tasks from the file.")

        logger.info("Application finished.")

    except FileNotFoundError as e:
        logger.error(f"Critical error: {e}")
    except Exception as e:
        logger.error(f"An unexpected critical error occurred: {e}", exc_info=True)
    finally:
        release_lock()


if __name__ == "__main__":
    main()
