"""
Handles file-based locking to prevent concurrent script execution.
"""
import os
import logging

logger = logging.getLogger(__name__)
LOCK_FILE = ".todo.lock"

def acquire_lock():
    """
    Acquires a lock by creating a .todo.lock file.

    Returns:
        bool: True if the lock was acquired, False otherwise.
    """
    if os.path.exists(LOCK_FILE):
        logger.error("Lock file already exists. Another instance may be running.")
        return False
    try:
        with open(LOCK_FILE, 'w', encoding='utf-8') as f:
            f.write(str(os.getpid()))
        logger.info(f"Lock acquired. PID: {os.getpid()}")
        return True
    except IOError as e:
        logger.error(f"Failed to acquire lock: {e}")
        return False

def release_lock():
    """
    Releases the lock by deleting the .todo.lock file.
    """
    if os.path.exists(LOCK_FILE):
        try:
            os.remove(LOCK_FILE)
            logger.info("Lock released.")
        except IOError as e:
            logger.error(f"Failed to release lock: {e}")

