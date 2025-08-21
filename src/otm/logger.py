# src/logger.py
"""
Configures the centralized logging system for the application.
"""
import logging
import sys

def setup_logging():
    """
    Sets up logging to both a file (todo.log) and the console.
    """
    # Create a logger object
    logger = logging.getLogger()
    logger.setLevel(logging.INFO) # Set the lowest level of logging to capture

    # Create a formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # File handler - logs to todo.log
    file_handler = logging.FileHandler('todo.log')
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    # Console handler - logs to stdout
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # Add handlers to the logger
    # Check if handlers have already been added to avoid duplication
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    logging.info("Logging has been setup.")
