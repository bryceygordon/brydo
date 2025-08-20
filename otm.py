#!/usr/bin/env python3
"""
Obsidian Task Manager (otm)

Main entry point for the command-line interface.
"""
import logging
from src.logger import setup_logging
from src.config import Config

def main():
    """
    Main function to run the application.
    """
    setup_logging()
    logger = logging.getLogger(__name__)
    logger.info("Application starting...")

    try:
        config = Config(filepath='todo.txt')
        logger.info("Configuration loaded successfully.")
        # You can uncomment the line below to test if the config is being read
        # print("Raw tasks found:", len(config.tasks_raw))
        # print("Tags config:", config.tags_config)
    except FileNotFoundError as e:
        logger.error(f"Critical error: {e}")
    except Exception as e:
        logger.error(f"An unexpected critical error occurred: {e}")

    logger.info("Application finished.")


if __name__ == "__main__":
    main()
